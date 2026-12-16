# -*- coding: utf-8 -*-
import base64
import html
import io
import json
import logging
import re

from odoo import _, api, fields, models
from odoo.exceptions import UserError

from ..services import ai_provider

_logger = logging.getLogger(__name__)


class EnsiasdCourse(models.Model):
    _name = "ensiasd.course"
    _description = "Support de cours ENSIASD"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "create_date desc"

    name = fields.Char(string="Titre du cours", required=True, tracking=True)
    code = fields.Char(string="Code module", tracking=True)
    filiere = fields.Selection(
        [("GI", "Génie Informatique"), ("MSI", "Management des Systèmes d'Information")],
        string="Filière",
        required=True,
        default="GI",
        tracking=True,
    )
    semester = fields.Selection(
        [("S1", "Semestre 1"), ("S2", "Semestre 2")],
        string="Semestre",
        default="S1",
    )
    professor_id = fields.Many2one(
        "res.users",
        string="Professeur",
        default=lambda self: self.env.user,
        tracking=True,
    )
    module_code = fields.Char(string="Référence module")
    description = fields.Text(string="Description / objectifs")

    source_file = fields.Binary(string="Support du cours", attachment=True)
    source_filename = fields.Char(string="Nom du fichier")
    source_text = fields.Text(
        string="Texte extrait",
        help="Texte extrait du support (mis en cache pour la génération du résumé).",
    )

    state = fields.Selection(
        [("draft", "Brouillon"),
         ("processing", "Génération en cours"),
         ("done", "Résumé disponible"),
         ("error", "Erreur")],
        string="État",
        default="draft",
        tracking=True,
    )
    student_visible = fields.Boolean(string="Visible par les étudiants", default=True)

    summary_ids = fields.One2many(
        "ensiasd.course.summary", "course_id", string="Résumés IA"
    )
    summary_count = fields.Integer(compute="_compute_summary_count", string="Nb résumés")

    @api.depends("summary_ids")
    def _compute_summary_count(self):
        for rec in self:
            rec.summary_count = len(rec.summary_ids)

    # ------------------------------------------------------------------ #
    # Extraction du texte
    # ------------------------------------------------------------------ #
    def _extract_text_from_file(self):
        self.ensure_one()
        if not self.source_file:
            return ""
        raw = base64.b64decode(self.source_file)
        name = (self.source_filename or "").lower()

        if name.endswith(".pdf"):
            try:
                from pypdf import PdfReader
            except ImportError as exc:
                raise UserError(
                    _("Le paquet Python 'pypdf' est requis pour lire les PDF. "
                      "Installez-le puis redémarrez Odoo.")
                ) from exc
            reader = PdfReader(io.BytesIO(raw))
            return "\n".join((page.extract_text() or "") for page in reader.pages)

        if name.endswith((".txt", ".md", ".csv")):
            for encoding in ("utf-8", "latin-1"):
                try:
                    return raw.decode(encoding)
                except UnicodeDecodeError:
                    continue
            return raw.decode("utf-8", errors="ignore")

        if name.endswith(".docx"):
            try:
                import docx  # python-docx
            except ImportError as exc:
                raise UserError(
                    _("Le paquet Python 'python-docx' est requis pour lire les .docx. "
                      "Installez-le puis redémarrez Odoo.")
                ) from exc
            document = docx.Document(io.BytesIO(raw))
            return "\n".join(p.text for p in document.paragraphs if p.text)

        raise UserError(
            _("Format de fichier non pris en charge : %s. "
              "Formats acceptés : PDF, TXT, MD, CSV, DOCX.") % name
        )

    def action_extract_text(self):
        for rec in self:
            text = rec._extract_text_from_file()
            rec.source_text = text
            if not text.strip():
                raise UserError(
                    _("Aucun texte n'a pu être extrait du support « %s ».") % rec.name
                )
        return True

    # ------------------------------------------------------------------ #
    # Configuration IA
    # ------------------------------------------------------------------ #
    def _get_ai_config(self):
        get = self.env["ir.config_parameter"].sudo().get_param
        provider = get("ensiasd.ai_provider", "ollama")
        conf = ai_provider.PROVIDERS.get(provider, ai_provider.PROVIDERS["ollama"])

        def as_int(value, default):
            try:
                return int(value)
            except (TypeError, ValueError):
                return default

        def as_float(value, default):
            try:
                return float(value)
            except (TypeError, ValueError):
                return default

        try:
            extra_body = json.loads(get("ensiasd.ai_extra_body", "") or "{}")
        except (TypeError, ValueError):
            extra_body = {}
        if not isinstance(extra_body, dict):
            extra_body = {}

        return {
            "provider": provider,
            "base_url": get("ensiasd.ai_base_url") or conf["base_url"],
            "model": get("ensiasd.ai_model") or conf["model"],
            "api_key": get("ensiasd.ai_api_key", ""),
            "language": get("ensiasd.ai_language", "Français"),
            "max_chars": as_int(get("ensiasd.ai_max_chars", 12000), 12000),
            "timeout": as_int(get("ensiasd.ai_timeout", 120), 120),
            "temperature": as_float(get("ensiasd.ai_temperature", 0.3), 0.3),
            "extra_body": extra_body,
        }

    # ------------------------------------------------------------------ #
    # Génération du résumé
    # ------------------------------------------------------------------ #
    def _text_to_html(self, text):
        lines = (text or "").splitlines()
        out, in_list = [], False
        for line in lines:
            stripped = line.strip()
            if not stripped:
                if in_list:
                    out.append("</ul>")
                    in_list = False
                continue
            if stripped.startswith("### "):
                if in_list:
                    out.append("</ul>")
                    in_list = False
                out.append("<h3>%s</h3>" % html.escape(stripped[4:]))
            elif re.match(r"^[-*•]\s+", stripped):
                if not in_list:
                    out.append("<ul>")
                    in_list = True
                item = re.sub(r"^[-*•]\s+", "", stripped)
                out.append("<li>%s</li>" % html.escape(item))
            else:
                if in_list:
                    out.append("</ul>")
                    in_list = False
                out.append("<p>%s</p>" % html.escape(stripped))
        if in_list:
            out.append("</ul>")
        return "\n".join(out)

    def action_generate_summary(self):
        self.ensure_one()
        if not self.source_file and not self.source_text:
            raise UserError(
                _("Veuillez déposer un support de cours (ou extraire un texte) "
                  "avant de générer un résumé.")
            )

        self.state = "processing"
        try:
            text = self.source_text or self._extract_text_from_file()
            text = (text or "").strip()
            if not text:
                raise UserError(_("Le support ne contient aucun texte exploitable."))
            self.source_text = text

            cfg = self._get_ai_config()
            result = ai_provider.summarize(
                content=text,
                title=self.name,
                filiere=dict(self._fields["filiere"].selection).get(self.filiere, self.filiere),
                semester=dict(self._fields["semester"].selection).get(self.semester, self.semester),
                language=cfg["language"],
                provider=cfg["provider"],
                base_url=cfg["base_url"],
                model=cfg["model"],
                api_key=cfg["api_key"],
                temperature=cfg["temperature"],
                timeout=cfg["timeout"],
                max_chars=cfg["max_chars"],
                extra_body=cfg["extra_body"],
            )

            summary = self.env["ensiasd.course.summary"].create({
                "course_id": self.id,
                "provider": result.get("provider", cfg["provider"]),
                "model_name": result.get("model", cfg["model"]),
                "language": cfg["language"],
                "raw_text": result["text"],
                "summary_text": self._text_to_html(result["text"]),
                "status": "done",
                "generated_by": self.env.user.id,
                "generated_at": fields.Datetime.now(),
                "duration_ms": result.get("duration_ms", 0),
                "source_word_count": len(text.split()),
                "summary_word_count": len(result["text"].split()),
                "usage_prompt": result.get("usage", {}).get("prompt_tokens", 0),
                "usage_completion": result.get("usage", {}).get("completion_tokens", 0),
            })
            self.state = "done"
            self.message_post(
                body=_("Résumé généré par l'IA (%(provider)s / %(model)s).",
                       provider=summary.provider, model=summary.model_name)
            )
            return {
                "type": "ir.actions.act_window",
                "name": _("Résumé généré"),
                "res_model": "ensiasd.course.summary",
                "res_id": summary.id,
                "view_mode": "form",
                "target": "current",
            }

        except Exception as exc:  # noqa: BLE001 - on journalise toute erreur métier/technique
            message = str(exc)
            self.state = "error"
            self.env["ensiasd.course.summary"].create({
                "course_id": self.id,
                "provider": self._get_ai_config()["provider"],
                "status": "error",
                "error_message": message,
                "generated_by": self.env.user.id,
                "generated_at": fields.Datetime.now(),
            })
            _logger.warning("Echec génération résumé cours %s: %s", self.id, message)
            return {
                "type": "ir.actions.client",
                "tag": "display_notification",
                "params": {
                    "title": _("Échec de la génération"),
                    "message": message,
                    "type": "danger",
                    "sticky": False,
                },
            }

    def action_view_summaries(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Résumés IA"),
            "res_model": "ensiasd.course.summary",
            "view_mode": "list,form",
            "domain": [("course_id", "=", self.id)],
            "context": {"default_course_id": self.id},
        }


class EnsiasdCourseSummary(models.Model):
    _name = "ensiasd.course.summary"
    _description = "Résumé de cours généré par IA"
    _order = "generated_at desc, id desc"

    course_id = fields.Many2one(
        "ensiasd.course", string="Cours", required=True,
        ondelete="cascade", index=True,
    )
    name = fields.Char(string="Intitulé", compute="_compute_name", store=True)
    provider = fields.Char(string="Fournisseur IA", readonly=True)
    model_name = fields.Char(string="Modèle IA", readonly=True)
    language = fields.Char(string="Langue", readonly=True)
    status = fields.Selection(
        [("done", "Généré"), ("error", "Erreur")],
        string="Statut", default="done", readonly=True,
    )
    summary_text = fields.Html(string="Résumé", readonly=True, sanitize=False)
    raw_text = fields.Text(string="Texte brut", readonly=True)
    error_message = fields.Text(string="Message d'erreur", readonly=True)
    generated_by = fields.Many2one("res.users", string="Généré par", readonly=True)
    generated_at = fields.Datetime(string="Généré le", readonly=True, default=fields.Datetime.now)
    duration_ms = fields.Integer(string="Durée (ms)", readonly=True)
    source_word_count = fields.Integer(string="Mots (source)", readonly=True)
    summary_word_count = fields.Integer(string="Mots (résumé)", readonly=True)
    usage_prompt = fields.Integer(string="Tokens entrée", readonly=True)
    usage_completion = fields.Integer(string="Tokens sortie", readonly=True)
    rating = fields.Selection(
        [("1", "Faible"), ("2", "Moyenne"), ("3", "Bonne"), ("4", "Très bonne")],
        string="Qualité évaluée",
        help="Évaluation manuelle de la qualité du résumé (recette).",
    )
    reviewer_note = fields.Text(string="Commentaire d'évaluation")
    student_visible = fields.Boolean(related="course_id.student_visible", store=True)

    @api.depends("course_id.name")
    def _compute_name(self):
        for rec in self:
            rec.name = _("Résumé — %s") % (rec.course_id.name or "")
