# -*- coding: utf-8 -*-
"""
Nettoyage et migration des 7 fichiers Excel vers des CSV prêts pour Odoo.

Étapes :
    1. Lecture des fichiers de data/
    2. Normalisation (noms, emails, téléphones, dates, filières, notes)
    3. Détection des doublons
    4. Validation métier (dates réelles, notes 0..20, modules connus, ...)
    5. Export des lignes valides  -> migration/clean/*.csv
       Export des lignes rejetées -> migration/rejected/*_rejected.csv
    6. Génération d'un rapport de qualité -> migration/quality_report.md

Usage :
    py -3 scripts/clean_and_export.py
"""

from __future__ import annotations

import csv
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "migration" / "clean"
REJ_DIR = ROOT / "migration" / "rejected"
OUT_DIR.mkdir(parents=True, exist_ok=True)
REJ_DIR.mkdir(parents=True, exist_ok=True)

MOIS_FR = {
    "janvier": 1, "fevrier": 2, "février": 2, "mars": 3, "avril": 4,
    "mai": 5, "juin": 6, "juillet": 7, "aout": 8, "août": 8,
    "septembre": 9, "octobre": 10, "novembre": 11, "decembre": 12, "décembre": 12,
}


# --------------------------------------------------------------------------- #
# Suivi qualité
# --------------------------------------------------------------------------- #
@dataclass
class Stats:
    name: str
    read: int = 0
    kept: int = 0
    corrected: int = 0
    rejected: int = 0
    corrections: list[tuple] = field(default_factory=list)  # (ligne, champ, avant, apres, raison)
    rejections: list[tuple] = field(default_factory=list)    # (ligne, raison, valeurs)

    def correct(self, line: int, champ: str, avant, apres, raison: str) -> None:
        self.corrected += 1
        self.corrections.append((line, champ, avant, apres, raison))

    def reject(self, line: int, raison: str, valeurs: tuple) -> None:
        self.rejected += 1
        self.rejections.append((line, raison, valeurs))


# --------------------------------------------------------------------------- #
# Helpers de normalisation
# --------------------------------------------------------------------------- #
def s(value) -> str:
    if value is None:
        return ""
    return str(value).strip()


def collapse(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def title_name(value) -> str:
    v = collapse(s(value))
    if not v:
        return ""
    # Majuscule au début de chaque mot, minuscule ailleurs ("EL AMRANI" -> "El Amrani")
    return " ".join(w[:1].upper() + w[1:].lower() for w in v.split(" "))


def normalize_email(value) -> tuple[str, bool]:
    v = s(value).lower()
    if not v:
        return "", False
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", v):
        return v, False
    return v, True


def normalize_phone(value) -> tuple[str, bool]:
    v = s(value)
    if not v:
        return "", False
    digits = re.sub(r"\D", "", v)
    if not digits:
        return "", False
    if digits.startswith("212"):
        digits = "0" + digits[3:]
    if not digits.startswith("0"):
        digits = "0" + digits
    if len(digits) != 10:
        return v, False
    return digits, True


def parse_date(value) -> date | None:
    """Retourne une date valide ou None. Lève ValueError si la date est invalide."""
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    v = collapse(str(value))
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d.%m.%Y", "%d-%m-%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(v, fmt).date()
        except ValueError:
            pass
    m = re.match(r"^(\d{1,2})\s+([A-Za-zÀ-ÿ]+)\s+(\d{4})$", v)
    if m:
        mois = MOIS_FR.get(m.group(2).lower())
        if mois:
            return date(int(m.group(3)), mois, int(m.group(1)))  # valide le jour
    raise ValueError(f"date illisible: {v!r}")


def normalize_filiere(value) -> str:
    v = collapse(s(value)).upper()
    if v in ("GI", "GÉNIE INFORMATIQUE", "GENIE INFORMATIQUE", "G. INFORMATIQUE"):
        return "GI"
    if v in ("MSI", "MANAGEMENT DES SYSTÈMES D'INFORMATION",
             "MANAGEMENT DES SYSTEMES D'INFORMATION", "MANAGEMENT SI"):
        return "MSI"
    if v.startswith("G"):
        return "GI"
    if v.startswith("M"):
        return "MSI"
    return ""


def normalize_note(value) -> tuple[float | None, bool, bool]:
    """Retourne (note, valide, present)."""
    if value is None or value == "":
        return None, True, False
    try:
        n = float(value)
    except (TypeError, ValueError):
        return None, False, True
    if n < 0 or n > 20:
        return n, False, True
    return round(n, 2), True, True


def read_xlsx(path: Path) -> tuple[list[str], list[dict]]:
    wb = load_workbook(path, data_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    headers = [collapse(s(h)) for h in rows[0]]
    data = []
    for i, row in enumerate(rows[1:], start=2):
        if all(c is None or s(c) == "" for c in row):
            continue
        data.append({"_line": i, **{headers[j]: row[j] for j in range(len(headers))}})
    return headers, data


def write_csv(path: Path, headers: list[str], rows: list[list]) -> None:
    with open(path, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(headers)
        w.writerows(rows)


# --------------------------------------------------------------------------- #
# Traitements par fichier
# --------------------------------------------------------------------------- #
def clean_etudiants(stats: Stats) -> list[list]:
    out, seen_cine, seen_email = [], set(), set()
    _, data = read_xlsx(DATA_DIR / "01_Etudiants.xlsx")
    stats.read = len(data)
    for r in data:
        ln = r["_line"]
        nom = title_name(r.get("Nom"))
        prenom = title_name(r.get("Prénom"))
        cine = collapse(s(r.get("CINE"))).upper()
        filiere = normalize_filiere(r.get("Filière"))
        if not nom or not prenom:
            stats.reject(ln, "Nom ou prénom vide", (nom, prenom, cine)); continue
        if not cine:
            stats.reject(ln, "CINE manquant", (nom, prenom)); continue
        if cine in seen_cine:
            stats.reject(ln, f"Doublon CINE {cine}", (nom, prenom, cine)); continue
        email, email_ok = normalize_email(r.get("Email"))
        if email and not email_ok:
            stats.correct(ln, "Email", r.get("Email"), "", "format email invalide -> vidé")
            email = ""
        if email and email in seen_email:
            stats.correct(ln, "Email", email, "", "email déjà utilisé -> vidé")
            email = ""
        tel, tel_ok = normalize_phone(r.get("Téléphone"))
        if s(r.get("Téléphone")) and not tel_ok:
            stats.correct(ln, "Téléphone", r.get("Téléphone"), tel, "format -> 10 chiffres")
        try:
            dn = parse_date(r.get("Date de naissance"))
        except ValueError:
            stats.correct(ln, "Date de naissance", r.get("Date de naissance"), "", "date invalide -> vidée")
            dn = None
        if r.get("Nom") != nom or r.get("Prénom") != prenom:
            stats.correct(ln, "Nom/Prénom", f"{r.get('Nom')}/{r.get('Prénom')}", f"{nom}/{prenom}", "normalisation")
        if not filiere:
            stats.reject(ln, "Filière inconnue", (r.get("Filière"),)); continue
        if str(r.get("Filière")).strip() != filiere:
            stats.correct(ln, "Filière", r.get("Filière"), filiere, "code normalisé")
        seen_cine.add(cine)
        if email:
            seen_email.add(email)
        out.append([
            cine, nom, prenom, dn.isoformat() if dn else "", email, tel, filiere,
            int(r.get("Niveau") or 1),
            (parse_date(r.get("Date inscription")).isoformat()
             if r.get("Date inscription") and _safe_date(r.get("Date inscription")) else ""),
        ])
    stats.kept = len(out)
    write_csv(OUT_DIR / "etudiants.csv",
              ["cine", "nom", "prenom", "date_naissance", "email", "telephone",
               "filiere", "niveau", "date_inscription"], out)
    return out


def _safe_date(v):
    try:
        return parse_date(v)
    except ValueError:
        return None


def clean_professeurs(stats: Stats) -> list[list]:
    out, seen = [], set()
    _, data = read_xlsx(DATA_DIR / "02_Professeurs.xlsx")
    stats.read = len(data)
    for r in data:
        ln = r["_line"]
        nom, prenom = title_name(r.get("Nom")), title_name(r.get("Prénom"))
        email, email_ok = normalize_email(r.get("Email"))
        if not nom or not prenom:
            stats.reject(ln, "Nom ou prénom vide", (nom, prenom)); continue
        key = email or f"{nom}|{prenom}".lower()
        if key in seen:
            stats.reject(ln, "Doublon professeur", (nom, prenom, email)); continue
        if email and not email_ok:
            stats.correct(ln, "Email", r.get("Email"), "", "format email invalide -> vidé"); email = ""
        tel, tel_ok = normalize_phone(r.get("Téléphone"))
        if s(r.get("Téléphone")) and not tel_ok:
            stats.correct(ln, "Téléphone", r.get("Téléphone"), tel, "format -> 10 chiffres")
        modules = collapse(s(r.get("Modules enseignés")))
        if not modules:
            stats.correct(ln, "Modules enseignés", "", "(à affecter)", "valeur manquante")
        seen.add(key)
        out.append([s(r.get("ID")), nom, prenom, email, tel,
                    s(r.get("Bureau")), modules, s(r.get("Statut"))])
    stats.kept = len(out)
    write_csv(OUT_DIR / "professeurs.csv",
              ["id", "nom", "prenom", "email", "telephone", "bureau",
               "modules", "statut"], out)
    return out


def clean_modules(stats: Stats) -> list[list]:
    out, seen = [], set()
    _, data = read_xlsx(DATA_DIR / "03_Modules_Filieres.xlsx")
    stats.read = len(data)
    for r in data:
        ln = r["_line"]
        code = collapse(s(r.get("Code module"))).upper()
        intitule = collapse(s(r.get("Intitulé")))
        if not code or not intitule:
            stats.reject(ln, "Code ou intitulé manquant", (code, intitule)); continue
        if code in seen:
            stats.reject(ln, f"Doublon module {code}", (code, intitule)); continue
        filiere = normalize_filiere(r.get("Filière"))
        if not filiere:
            stats.reject(ln, "Filière inconnue", (r.get("Filière"),)); continue
        credits = r.get("Crédits")
        if credits in (None, ""):
            stats.correct(ln, "Crédits", "", 0, "valeur manquante -> 0 (à compléter)")
            credits = 0
        seen.add(code)
        out.append([code, intitule, filiere, s(r.get("Semestre")), int(credits),
                    collapse(s(r.get("Professeur"))), int(r.get("Volume horaire") or 0)])
    stats.kept = len(out)
    write_csv(OUT_DIR / "modules.csv",
              ["code", "intitule", "filiere", "semestre", "credits",
               "professeur", "volume_horaire"], out)
    return out


def clean_horaires(stats: Stats, modules: set[str], profs: set[str]) -> list[list]:
    out = []
    _, data = read_xlsx(DATA_DIR / "04_Horaires.xlsx")
    stats.read = len(data)
    for r in data:
        ln = r["_line"]
        code = collapse(s(r.get("Module"))).upper()
        if code not in modules:
            stats.reject(ln, f"Module inconnu {code}", (code,)); continue
        debut, fin = s(r.get("Heure début")), s(r.get("Heure fin"))
        for champ, val in (("Heure début", debut), ("Heure fin", fin)):
            m = re.match(r"^(\d{1,2})h(\d{2})$", val)
            if m:
                new = f"{int(m.group(1)):02d}:{m.group(2)}"
                stats.correct(ln, champ, val, new, "format horaire normalisé")
                if champ == "Heure début":
                    debut = new
                else:
                    fin = new
        salle = collapse(s(r.get("Salle")))
        if not salle:
            stats.correct(ln, "Salle", "", "À définir", "valeur manquante")
            salle = "À définir"
        prof = collapse(s(r.get("Professeur")))
        if prof not in profs:
            stats.correct(ln, "Professeur", prof, prof, "professeur non référencé (à vérifier)")
        out.append([code, prof, collapse(s(r.get("Jour"))), debut, fin,
                    salle, s(r.get("Semestre"))])
    stats.kept = len(out)
    write_csv(OUT_DIR / "horaires.csv",
              ["module", "professeur", "jour", "heure_debut", "heure_fin",
               "salle", "semestre"], out)
    return out


def clean_sessions(stats: Stats, fichier: str, sortie: str,
                   modules: set[str]) -> list[list]:
    out = []
    _, data = read_xlsx(DATA_DIR / fichier)
    stats.read = len(data)
    date_field = [k for k in data[0].keys() if "Date" in k and k != "_line"][0]
    for r in data:
        ln = r["_line"]
        code = collapse(s(r.get("Module"))).upper()
        filiere = normalize_filiere(r.get("Filière"))
        if code not in modules:
            stats.reject(ln, f"Module inconnu {code}", (code,)); continue
        try:
            d = parse_date(r.get(date_field))
            if d is None:
                raise ValueError
        except ValueError:
            stats.reject(ln, f"Date invalide: {r.get(date_field)!r}",
                         (code, r.get(date_field))); continue
        surveillants = collapse(s(r.get("Surveillants")))
        if not surveillants:
            stats.correct(ln, "Surveillants", "", "(à affecter)", "valeur manquante")
            surveillants = ""
        out.append([filiere, code, d.isoformat(), s(r.get("Heure")),
                    collapse(s(r.get("Salle"))), surveillants])
    stats.kept = len(out)
    write_csv(OUT_DIR / sortie,
              ["filiere", "module", "date", "heure", "salle", "surveillants"], out)
    return out


def clean_notes(stats: Stats, modules: set[str]) -> list[list]:
    out = []
    _, data = read_xlsx(DATA_DIR / "07_Notes.xlsx")
    stats.read = len(data)
    for r in data:
        ln = r["_line"]
        code = collapse(s(r.get("Module"))).upper()
        cine = collapse(s(r.get("CINE"))).upper()
        if code not in modules:
            stats.reject(ln, f"Module inconnu {code}", (cine, code)); continue
        if not cine:
            stats.reject(ln, "CINE manquant", (code,)); continue
        cc, cc_ok, cc_present = normalize_note(r.get("Note contrôle"))
        ex, ex_ok, ex_present = normalize_note(r.get("Note examen"))
        if cc_present and not cc_ok:
            stats.correct(ln, "Note contrôle", r.get("Note contrôle"), "", "hors bornes 0..20 -> vidée"); cc = None
        if ex_present and not ex_ok:
            stats.correct(ln, "Note examen", r.get("Note examen"), "", "hors bornes 0..20 -> vidée"); ex = None
        # Recalcul systématique de la note finale si possible
        finale = None
        if cc is not None and ex is not None:
            finale = round(0.4 * cc + 0.6 * ex, 2)
            raw_fin = r.get("Note finale")
            raw_val, raw_ok, raw_present = normalize_note(raw_fin)
            if raw_present and (not raw_ok or raw_val != finale):
                stats.correct(ln, "Note finale", raw_fin, finale,
                              "recalculée = 0,4*CC + 0,6*EX")
        else:
            raw_val, raw_ok, raw_present = normalize_note(r.get("Note finale"))
            if raw_present and raw_ok:
                finale = raw_val
            elif raw_present and not raw_ok:
                stats.reject(ln, "Note finale hors bornes et non recalculable",
                             (cine, code, r.get("Note finale"))); continue
        filiere = normalize_filiere(r.get("Filière"))
        out.append([cine, title_name(r.get("Nom")), title_name(r.get("Prénom")),
                    filiere, code,
                    "" if cc is None else cc, "" if ex is None else ex,
                    "" if finale is None else finale, s(r.get("Semestre"))])
    stats.kept = len(out)
    write_csv(OUT_DIR / "notes.csv",
              ["cine", "nom", "prenom", "filiere", "module", "note_controle",
               "note_examen", "note_finale", "semestre"], out)
    return out


# --------------------------------------------------------------------------- #
# Rapport de qualité
# --------------------------------------------------------------------------- #
def write_rejected(stats: Stats) -> None:
    if not stats.rejections:
        return
    with open(REJ_DIR / f"{stats.name}_rejected.csv", "w", newline="",
              encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["ligne_source", "raison", "valeurs"])
        for ln, raison, valeurs in stats.rejections:
            w.writerow([ln, raison, " | ".join(str(v) for v in valeurs)])


def write_report(all_stats: list[Stats]) -> None:
    lines = []
    lines.append("# Rapport de qualité des données — Migration ENSIASD\n")
    lines.append("> Généré automatiquement par `scripts/clean_and_export.py`.\n")
    lines.append("## Synthèse\n")
    lines.append("| Fichier | Lignes lues | Lignes retenues | Corrections | Lignes rejetées |")
    lines.append("|---|---:|---:|---:|---:|")
    tot = [0, 0, 0, 0]
    for st in all_stats:
        lines.append(f"| {st.name} | {st.read} | {st.kept} | {st.corrected} | {st.rejected} |")
        tot = [tot[0] + st.read, tot[1] + st.kept, tot[2] + st.corrected, tot[3] + st.rejected]
    lines.append(f"| **Total** | **{tot[0]}** | **{tot[1]}** | **{tot[2]}** | **{tot[3]}** |")
    lines.append("")

    lines.append("## Détail des corrections\n")
    for st in all_stats:
        if not st.corrections:
            continue
        lines.append(f"### {st.name}\n")
        lines.append("| Ligne | Champ | Avant | Après | Raison |")
        lines.append("|---:|---|---|---|---|")
        for ln, champ, av, ap, raison in st.corrections:
            av = str(av).replace("|", "\\|")
            ap = str(ap).replace("|", "\\|")
            lines.append(f"| {ln} | {champ} | `{av}` | `{ap}` | {raison} |")
        lines.append("")

    lines.append("## Lignes rejetées\n")
    for st in all_stats:
        if not st.rejections:
            continue
        lines.append(f"### {st.name}\n")
        lines.append("| Ligne source | Raison | Valeurs |")
        lines.append("|---:|---|---|")
        for ln, raison, valeurs in st.rejections:
            vals = " / ".join(str(v) for v in valeurs).replace("|", "\\|")
            lines.append(f"| {ln} | {raison} | {vals} |")
        lines.append("")

    (ROOT / "migration" / "quality_report.md").write_text(
        "\n".join(lines), encoding="utf-8")
    print("  [OK] migration/quality_report.md")


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main() -> None:
    print("Nettoyage & migration des données ...\n")

    st_etu = Stats("01_Etudiants")
    st_pro = Stats("02_Professeurs")
    st_mod = Stats("03_Modules_Filieres")
    st_hor = Stats("04_Horaires")
    st_ctl = Stats("05_Controles")
    st_exa = Stats("06_Examens")
    st_not = Stats("07_Notes")

    etudiants = clean_etudiants(st_etu)
    professeurs = clean_professeurs(st_pro)
    modules = clean_modules(st_mod)
    module_codes = {m[0] for m in modules}
    prof_names = {f"{p[2]} {p[1]}" for p in professeurs} | {f"{p[1]} {p[2]}" for p in professeurs}
    clean_horaires(st_hor, module_codes, prof_names)
    clean_sessions(st_ctl, "05_Controles.xlsx", "controles.csv", module_codes)
    clean_sessions(st_exa, "06_Examens.xlsx", "examens.csv", module_codes)
    clean_notes(st_not, module_codes)

    all_stats = [st_etu, st_pro, st_mod, st_hor, st_ctl, st_exa, st_not]
    for st in all_stats:
        write_rejected(st)

    print(f"  Étudiants retenus   : {len(etudiants)}")
    print(f"  Professeurs retenus : {len(professeurs)}")
    print(f"  Modules retenus     : {len(modules)}")
    write_report(all_stats)
    print("\nTerminé. CSV propres dans 'migration/clean/'")


if __name__ == "__main__":
    main()
