# -*- coding: utf-8 -*-
"""
Import des CSV nettoyés (migration/clean/) dans les modules standards d'Odoo 19.

Utilise la méthode `load()` d'Odoo, c'est-à-dire le même moteur que l'assistant
« Importer » de l'interface : chaque ligne est validée par l'ORM, et les erreurs
sont renvoyées ligne par ligne.

    Étudiants   -> Contacts      (res.partner, étiquettes Étudiant + filière)
    Professeurs -> Employés      (hr.employee + compte utilisateur Professeur)
    Modules     -> eLearning     (slide.channel, étiquettes filière / semestre)
    Horaires    -> Calendrier    (calendar.event récurrent, catégorie Cours)
    Contrôles   -> Calendrier    (calendar.event, catégorie Contrôle + surveillants)
    Examens     -> Calendrier    (calendar.event, catégorie Examen + surveillants)
    Notes       -> non importées (aucun modèle standard : voir le rapport)

Un contrôle qualité post-import détecte les anomalies que le nettoyage n'a pas
traitées (conflits d'emploi du temps, surveillant en double, épreuve un week-end…)
et les consigne dans migration/post_import_report.md.

Usage :  python scripts/import_odoo.py [url] [base] [login] [mot_de_passe]
"""
import csv
import sys
import xmlrpc.client
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

URL, DB, LOGIN, PWD = (sys.argv[1:5] + ["http://localhost:8069", "ensiasd", "admin", "admin"][len(sys.argv[1:5]):])
ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "migration" / "clean"
TZ = ZoneInfo("Africa/Casablanca")
JOURS = {"Lundi": 0, "Mardi": 1, "Mercredi": 2, "Jeudi": 3, "Vendredi": 4, "Samedi": 5, "Dimanche": 6}
WD = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
SEMESTER_START = {"S1": date(2025, 2, 3), "S2": date(2025, 2, 3)}   # semaine de reprise
WEEKS = 14

common = xmlrpc.client.ServerProxy(f"{URL}/xmlrpc/2/common")
UID = common.authenticate(DB, LOGIN, PWD, {})
models = xmlrpc.client.ServerProxy(f"{URL}/xmlrpc/2/object", allow_none=True)
anomalies, stats = [], []


def x(model, method, *args, **kw):
    return models.execute_kw(DB, UID, PWD, model, method, list(args), kw)


def read_csv(name):
    with open(CLEAN / name, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def get_or_create(model, domain, vals):
    ids = x(model, "search", domain, limit=1)
    return ids[0] if ids else x(model, "create", vals)


def xmlid(ref):
    mod, name = ref.split(".")
    return x("ir.model.data", "search_read", [("module", "=", mod), ("name", "=", name)], fields=["res_id"])[0]["res_id"]


def utc(d, hhmm):
    h, m = map(int, hhmm.split(":"))
    local = datetime(d.year, d.month, d.day, h, m, tzinfo=TZ)
    return local.astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%d %H:%M:%S")


def load(model, fields, rows, label):
    res = x(model, "load", fields, rows)
    errors = [m for m in res.get("messages", []) if m.get("type") == "error"]
    ok = len([i for i in (res.get("ids") or []) if i])
    stats.append((label, model, len(rows), ok, len(errors)))
    for e in errors:
        anomalies.append((label, f"ligne {e.get('rows', {}).get('from', '?') + 2}", e["message"], "rejetée par Odoo"))
    return res.get("ids") or []


# ------------------------------------------------------------------ société
company_id = x("res.users", "read", [UID], ["company_id"])[0]["company_id"][0]
ma = x("res.country", "search", [("code", "=", "MA")])[0]
x("res.company", "write", [company_id], {"name": "ENSIASD Taroudant", "country_id": ma,
                                          "city": "Taroudant", "email": "contact@ensiasd.ma"})
logo = ROOT / "report" / "assets" / "logo_ensiasd.png"
if logo.exists():
    import base64
    x("res.company", "write", [company_id], {"logo": base64.b64encode(logo.read_bytes()).decode()})

# ------------------------------------------------------------------ étiquettes
tag = {n: get_or_create("res.partner.category", [("name", "=", n)], {"name": n})
       for n in ["Étudiant", "Professeur", "GI", "MSI"]}

# ------------------------------------------------------------------ 1. Étudiants -> Contacts
etu = read_csv("etudiants.csv")
rows = []
for r in etu:
    rows.append([
        f"ensiasd_migration.etudiant_{r['cine']}", f"{r['prenom']} {r['nom']}", r["cine"], r["email"], r["telephone"],
        f"Étudiant,{r['filiere']}",
        f"Filière {r['filiere']} — niveau {r['niveau']} — né(e) le {r['date_naissance']} — "
        f"inscrit(e) le {r['date_inscription']}",
    ])
load("res.partner", ["id", "name", "ref", "email", "phone", "category_id", "comment"], rows, "Étudiants")

# ------------------------------------------------------------------ 2. Professeurs -> Employés (+ utilisateurs)
dept = get_or_create("hr.department", [("name", "=", "Corps enseignant")], {"name": "Corps enseignant"})
g_prof = xmlid("ensiasd_course_summary.group_ensiasd_professor")
g_user = xmlid("base.group_user")
profs = read_csv("professeurs.csv")
modules = read_csv("modules.csv")
prof_user, prof_partner = {}, {}
for p in profs:
    full = f"{p['prenom']} {p['nom']}"
    taught = sorted({m["code"] for m in modules if m["professeur"] == full})
    declared = sorted({c.strip() for c in p["modules"].split(",") if c.strip()})
    if taught != declared:
        anomalies.append(("Professeurs", full, f"modules déclarés {declared or '∅'} ≠ fichier Modules {taught}",
                          "fichier Modules retenu comme référence"))
    uid = get_or_create("res.users", [("login", "=", p["email"])], {
        "name": full, "login": p["email"], "email": p["email"], "password": "ensiasd2026",
        "group_ids": [(6, 0, [g_user, g_prof])], "tz": "Africa/Casablanca", "lang": "fr_FR"})
    partner = x("res.users", "read", [uid], ["partner_id"])[0]["partner_id"][0]
    x("res.partner", "write", [partner], {"phone": p["telephone"], "category_id": [(4, tag["Professeur"])]})
    prof_user[full], prof_partner[full] = uid, partner
    emp_tags = [get_or_create("hr.employee.category", [("name", "=", c)], {"name": c}) for c in taught]
    loc = get_or_create("hr.work.location", [("name", "=", f"Bureau {p['bureau']}")],
                        {"name": f"Bureau {p['bureau']}", "location_type": "office",
                         "address_id": x("res.company", "read", [company_id], ["partner_id"])[0]["partner_id"][0]})
    emp = x("hr.employee", "search", [("work_email", "=", p["email"])])
    vals = {"name": full, "work_email": p["email"], "work_phone": p["telephone"],
            "job_title": f"Professeur {p['statut'].lower()}", "department_id": dept,
            "work_location_id": loc, "category_ids": [(6, 0, emp_tags)], "user_id": uid,
            "identification_id": p["id"]}
    if emp:
        x("hr.employee", "write", emp, vals)
    else:
        x("hr.employee", "create", vals)
stats.append(("Professeurs", "hr.employee + res.users", len(profs), len(profs), 0))

# ------------------------------------------------------------------ 3. Modules -> eLearning
grp = get_or_create("slide.channel.tag.group", [("name", "=", "Filière")], {"name": "Filière"})
grp_s = get_or_create("slide.channel.tag.group", [("name", "=", "Semestre")], {"name": "Semestre"})
ctag = {}
for n, g in [("GI", grp), ("MSI", grp), ("S1", grp_s), ("S2", grp_s)]:
    ctag[n] = get_or_create("slide.channel.tag", [("name", "=", n)], {"name": n, "group_id": g})
for m in modules:
    title = m["intitule"]
    if title.isupper():
        anomalies.append(("Modules", m["code"], f"intitulé en majuscules « {title} »", "casse normalisée"))
        title = title.capitalize().replace("intégration", "intégration").replace("Erp", "ERP")
        title = "ERP et intégration" if m["code"] == "MSI103" else title
    if m["credits"] in ("", "0"):
        anomalies.append(("Modules", m["code"], "crédits = 0 (valeur manquante remplacée)", "à compléter par la scolarité"))
    name = f"{m['code']} — {title}"
    vals = {"name": name, "user_id": prof_user[m["professeur"]], "channel_type": "training",
            "tag_ids": [(6, 0, [ctag[m["filiere"]], ctag[m["semestre"]]])],
            "description": f"Module {m['code']} — filière {m['filiere']}, {m['semestre']}, "
                           f"{m['credits']} crédits, {m['volume_horaire']} h. Responsable : {m['professeur']}.",
            "is_published": True, "enroll": "invite", "visibility": "members"}
    cid = x("slide.channel", "search", [("name", "=like", f"{m['code']} —%")])
    x("slide.channel", "write", cid, vals) if cid else x("slide.channel", "create", vals)
stats.append(("Modules", "slide.channel", len(modules), len(modules), 0))

# ------------------------------------------------------------------ calendrier
cat = {n: get_or_create("calendar.event.type", [("name", "=", n)], {"name": n})
       for n in ["Cours", "Contrôle", "Examen"]}
mod_name = {m["code"]: m["intitule"] if not m["intitule"].isupper() else "ERP et intégration" for m in modules}
x("calendar.event", "unlink", x("calendar.event", "search", [("categ_ids", "in", list(cat.values()))]))

# 4. Horaires (récurrents)
hor = read_csv("horaires.csv")
slots = defaultdict(list)
n_ok = 0
for i, h in enumerate(hor, start=2):
    s, e = h["heure_debut"], h["heure_fin"]
    dur = (datetime.strptime(e, "%H:%M") - datetime.strptime(s, "%H:%M")).seconds / 3600
    if dur > 3:
        anomalies.append(("Horaires", f"ligne {i}", f"{h['module']} {h['jour']} {s}–{e} : séance de {dur:.2f} h",
                          "non importée, à valider par le planning"))
        continue
    key = (h["professeur"], h["jour"])
    for (os_, oe, om) in slots[key]:
        if s < oe and os_ < e:
            anomalies.append(("Horaires", f"ligne {i}", f"conflit {h['professeur']} {h['jour']} {s} avec {om}", "à arbitrer"))
    slots[key].append((s, e, h["module"]))
    start = SEMESTER_START[h["semestre"]] + timedelta(days=JOURS[h["jour"]])
    vals = {"name": f"{h['module']} — {mod_name[h['module']]}", "start": utc(start, s), "stop": utc(start, e),
            "location": h["salle"] if h["salle"] != "À définir" else "Salle à définir",
            "categ_ids": [(6, 0, [cat["Cours"]])], "user_id": prof_user[h["professeur"]],
            "partner_ids": [(6, 0, [prof_partner[h["professeur"]]])],
            "recurrency": True, "event_tz": "Africa/Casablanca", "rrule_type": "weekly", "interval": 1, "end_type": "count", "count": WEEKS,
            WD[JOURS[h["jour"]]]: True, "description": f"Séance hebdomadaire — {h['semestre']}"}
    x("calendar.event", "create", vals)
    n_ok += 1
stats.append(("Horaires", "calendar.event (récurrent)", len(hor), n_ok, len(hor) - n_ok))

# 5-6. Contrôles et examens
for fname, label, catn in [("controles.csv", "Contrôles", "Contrôle"), ("examens.csv", "Examens", "Examen")]:
    rows = read_csv(fname)
    for i, r in enumerate(rows, start=2):
        d = date.fromisoformat(r["date"])
        if d.weekday() >= 5:
            anomalies.append((label, f"ligne {i}", f"{r['module']} le {d.strftime('%d/%m/%Y')} "
                              f"({'samedi' if d.weekday() == 5 else 'dimanche'})", "importée, à confirmer"))
        names = [n.strip() for n in r["surveillants"].split(";") if n.strip()]
        if len(names) != len(set(names)):
            anomalies.append((label, f"ligne {i}", f"{r['module']} : surveillant en double ({names[0]})",
                              "dédoublonné, 2e surveillant à affecter"))
        if not names:
            anomalies.append((label, f"ligne {i}", f"{r['module']} : aucun surveillant", "à affecter"))
        sv = sorted(set(names))
        x("calendar.event", "create", {
            "name": f"{catn} {r['module']} — {mod_name[r['module']]}", "start": utc(d, r["heure"]),
            "stop": utc(d, (datetime.strptime(r["heure"], "%H:%M") + timedelta(hours=2)).strftime("%H:%M")),
            "location": r["salle"], "categ_ids": [(6, 0, [cat[catn]])],
            "partner_ids": [(6, 0, [prof_partner[n] for n in sv])],
            "description": f"Filière {r['filiere']} — Surveillants : {', '.join(sv) or 'à affecter'}"})
    stats.append((label, "calendar.event", len(rows), len(rows), 0))

# 7. Notes : contrôle de cohérence uniquement
notes = read_csv("notes.csv")
cine = {r["cine"] for r in etu}
bad = 0
for i, n in enumerate(notes, start=2):
    if "" in (n["note_controle"], n["note_examen"], n["note_finale"]):
        anomalies.append(("Notes", f"ligne {i}", f"{n['cine']} {n['module']} : note manquante "
                          f"(CC={n['note_controle'] or '∅'}, EX={n['note_examen'] or '∅'})", "à compléter par le professeur"))
        bad += 1
        continue
    cc, ex, fi = float(n["note_controle"]), float(n["note_examen"]), float(n["note_finale"])
    if n["cine"] not in cine:
        anomalies.append(("Notes", f"ligne {i}", f"CINE {n['cine']} inconnu", "à vérifier")); bad += 1
    elif abs(round(0.4 * cc + 0.6 * ex, 2) - fi) > 0.011:
        anomalies.append(("Notes", f"ligne {i}", f"note finale {fi} ≠ 0,4·CC+0,6·EX", "à recalculer")); bad += 1
stats.append(("Notes", "— (aucun modèle standard)", len(notes), 0, 0))

# ------------------------------------------------------------------ rapport
out = ["# Contrôle qualité post-import (Odoo 19)", "",
       f"Généré le {datetime.now():%Y-%m-%d %H:%M} sur la base `{DB}` par `scripts/import_odoo.py`.", "",
       "| Fichier | Modèle Odoo | Lignes | Importées | Rejetées |", "|---|---|---:|---:|---:|"]
out += [f"| {a} | `{b}` | {c} | {d} | {e} |" for a, b, c, d, e in stats]
out += ["", f"Notes : {len(notes)} lignes contrôlées, {bad} incohérence(s).", "",
        "## Anomalies détectées", "", "| Fichier | Ligne / objet | Anomalie | Traitement |", "|---|---|---|---|"]
out += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in anomalies]
(ROOT / "migration" / "post_import_report.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out))
