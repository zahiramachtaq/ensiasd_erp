# -*- coding: utf-8 -*-
"""
Génération des 7 fichiers Excel du "système existant" de l'ENSIASD Taroudant.

Ce script produit des données fictives réalistes mais volontairement "bruitées"
(doublons, formats incohérents, valeurs manquantes, valeurs hors bornes) afin que
le travail de nettoyage / migration fasse réellement partie du projet.

Exigences du cahier des charges :
    - au moins 30 étudiants
    - 8 professeurs
    - 10 modules
    - 2 filières

Usage :
    py -3 scripts/generate_data.py
"""

from __future__ import annotations

import random
from datetime import date, timedelta
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #
SEED = 20251212
random.seed(SEED)

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
HEADER_FONT = Font(bold=True, color="FFFFFF")
NOISE_FILL = PatternFill("solid", fgColor="FCE4D6")  # (non utilisé dans l'export)


# --------------------------------------------------------------------------- #
# Référentiels
# --------------------------------------------------------------------------- #
FILIERES = [
    {"code": "GI", "nom": "Génie Informatique", "responsable": "Karim El Amrani"},
    {"code": "MSI", "nom": "Management des Systèmes d'Information", "responsable": "Nadia Chraibi"},
]

MODULES = [
    {"code": "GI101", "intitule": "Programmation Python", "filiere": "GI", "semestre": "S1", "credits": 6, "vh": 56, "prof": "Karim El Amrani"},
    {"code": "GI102", "intitule": "Bases de données", "filiere": "GI", "semestre": "S1", "credits": 6, "vh": 56, "prof": "Fatima Zahra Benali"},
    {"code": "GI103", "intitule": "Réseaux informatiques", "filiere": "GI", "semestre": "S2", "credits": 5, "vh": 48, "prof": "Youssef Ouazzani"},
    {"code": "GI104", "intitule": "Systèmes d'exploitation", "filiere": "GI", "semestre": "S2", "credits": 5, "vh": 48, "prof": "Salma Idrissi"},
    {"code": "GI105", "intitule": "Développement Web", "filiere": "GI", "semestre": "S1", "credits": 4, "vh": 40, "prof": "Karim El Amrani"},
    {"code": "MSI101", "intitule": "Comptabilité générale", "filiere": "MSI", "semestre": "S1", "credits": 6, "vh": 56, "prof": "Mohamed Alaoui"},
    {"code": "MSI102", "intitule": "Gestion de projet", "filiere": "MSI", "semestre": "S1", "credits": 5, "vh": 48, "prof": "Nadia Chraibi"},
    {"code": "MSI103", "intitule": "ERP et intégration", "filiere": "MSI", "semestre": "S2", "credits": 6, "vh": 56, "prof": "Hamza Tazi"},
    {"code": "MSI104", "intitule": "Marketing digital", "filiere": "MSI", "semestre": "S2", "credits": 4, "vh": 40, "prof": "Imane Berrada"},
    {"code": "MSI105", "intitule": "Business Intelligence", "filiere": "MSI", "semestre": "S1", "credits": 5, "vh": 48, "prof": "Fatima Zahra Benali"},
]

PROFESSEURS = [
    {"id": "P001", "nom": "El Amrani", "prenom": "Karim", "email": "k.elamrani@ensiasd.ma", "tel": "0661122334", "bureau": "B-101", "statut": "Permanent", "modules": "GI101, GI105"},
    {"id": "P002", "nom": "Benali", "prenom": "Fatima Zahra", "email": "fz.benali@ensiasd.ma", "tel": "0662233445", "bureau": "B-102", "statut": "Permanent", "modules": "GI102, MSI105"},
    {"id": "P003", "nom": "Ouazzani", "prenom": "Youssef", "email": "y.ouazzani@ensiasd.ma", "tel": "0663344556", "bureau": "B-103", "statut": "Permanent", "modules": "GI103"},
    {"id": "P004", "nom": "Idrissi", "prenom": "Salma", "email": "s.idrissi@ensiasd.ma", "tel": "0664455667", "bureau": "B-104", "statut": "Permanent", "modules": "GI104"},
    {"id": "P005", "nom": "Alaoui", "prenom": "Mohamed", "email": "m.alaoui@ensiasd.ma", "tel": "0665566778", "bureau": "B-105", "statut": "Permanent", "modules": "MSI101"},
    {"id": "P006", "nom": "Chraibi", "prenom": "Nadia", "email": "n.chraibi@ensiasd.ma", "tel": "0666677889", "bureau": "B-106", "statut": "Permanent", "modules": "MSI102"},
    {"id": "P007", "nom": "Tazi", "prenom": "Hamza", "email": "h.tazi@ensiasd.ma", "tel": "0667788990", "bureau": "B-107", "statut": "Vacataire", "modules": "MSI103"},
    {"id": "P008", "nom": "Berrada", "prenom": "Imane", "email": "i.berrada@ensiasd.ma", "tel": "0668899001", "bureau": "B-108", "statut": "Vacataire", "modules": "MSI104"},
]

PRENOMS_H = ["Youssef", "Mehdi", "Anas", "Hamza", "Amine", "Ayoub", "Reda", "Ilyas", "Othmane", "Zakaria", "Bilal", "Soufiane", "Achraf", "Yassine", "Nabil", "Omar"]
PRENOMS_F = ["Salma", "Sara", "Imane", "Hajar", "Nada", "Aya", "Meryem", "Chaimae", "Khadija", "Lina", "Sofia", "Rim", "Zineb", "Nour", "Assia", "Ghita"]
NOMS = ["El Amrani", "Benali", "Ouazzani", "Idrissi", "Alaoui", "Chraibi", "Tazi", "Berrada", "Bennani", "El Fassi", "Lahlou", "Cherkaoui", "Mansouri", "Zeroual", "Bouzidi", "Ait Taleb", "El Khattabi", "Saidi", "Rachidi", "Haddadi"]

SALLES = ["A-101", "A-102", "A-201", "B-101", "B-202", "Amphi 1", "Amphi 2", "Labo Info 1", "Labo Info 2"]
JOURS = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi"]
CRENEAUX = [("08:30", "10:00"), ("10:15", "11:45"), ("14:00", "15:30"), ("15:45", "17:15")]


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def f_date(d: date, fmt: str) -> str:
    """Formate une date selon différentes conventions (pour créer du bruit)."""
    if fmt == "iso":
        return d.strftime("%Y-%m-%d")
    if fmt == "fr":
        return d.strftime("%d/%m/%Y")
    if fmt == "long":
        mois = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet",
                "août", "septembre", "octobre", "novembre", "décembre"]
        return f"{d.day} {mois[d.month - 1]} {d.year}"
    if fmt == "dot":
        return d.strftime("%d.%m.%Y")
    return d.strftime("%d/%m/%Y")


def noisy_date(d: date) -> str:
    return f_date(d, random.choice(["iso", "fr", "long", "dot", "fr"]))


def noisy_tel(tel: str) -> str:
    style = random.choice(["plain", "spaced", "dashed", "intl", "plain"])
    if style == "spaced":
        return f"{tel[:2]} {tel[2:4]} {tel[4:6]} {tel[6:8]} {tel[8:]}"
    if style == "dashed":
        return f"{tel[:2]}-{tel[2:4]}-{tel[4:6]}-{tel[6:8]}-{tel[8:]}"
    if style == "intl":
        return f"+212 {tel[1:2]} {tel[2:4]} {tel[4:6]} {tel[6:8]} {tel[8:]}"
    return tel


def noisy_email(email: str) -> str:
    style = random.choice(["lower", "upper", "spaces", "lower", "lower"])
    if style == "upper":
        return email.upper()
    if style == "spaces":
        return f"  {email} "
    return email


def maybe_missing(value, prob=0.06):
    return "" if random.random() < prob else value


def noisy_name(name: str) -> str:
    style = random.choice(["clean", "clean", "upper", "space"])
    if style == "upper":
        return name.upper()
    if style == "space":
        return f" {name}  "
    return name


def write_sheet(path: Path, title: str, headers: list[str], rows: list[list]) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = title
    ws.append(headers)
    for c in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=c)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    for r in rows:
        ws.append(r)
    for i, h in enumerate(headers, start=1):
        width = max(len(str(h)) + 2, 14)
        ws.column_dimensions[get_column_letter(i)].width = width
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    wb.save(path)
    print(f"  [OK] {path.name:28s} -> {len(rows)} lignes")


# --------------------------------------------------------------------------- #
# 1. Étudiants
# --------------------------------------------------------------------------- #
def build_etudiants() -> list[list]:
    rows = []
    used_cine = set()
    n = 0
    # 32 étudiants uniques : 16 GI + 16 MSI
    for filiere, count in (("GI", 16), ("MSI", 16)):
        for _ in range(count):
            n += 1
            prenom = random.choice(PRENOMS_H if random.random() < 0.5 else PRENOMS_F)
            nom = random.choice(NOMS)
            cine = f"{random.choice('ABCDEFGH')}{random.randint(100000, 999999)}"
            while cine in used_cine:
                cine = f"{random.choice('ABCDEFGH')}{random.randint(100000, 999999)}"
            used_cine.add(cine)
            dn = date(random.randint(2001, 2006), random.randint(1, 12), random.randint(1, 28))
            email = f"{prenom.lower()}.{nom.lower().replace(' ', '')}{n}@etu.ensiasd.ma"
            filiere_label = "GI" if random.random() < 0.5 else filiere
            rows.append([
                f"E{n:03d}",
                noisy_name(nom),
                noisy_name(prenom),
                cine,
                noisy_date(dn),
                maybe_missing(noisy_email(email), 0.05),
                maybe_missing(noisy_tel(f"06{random.randint(10000000, 99999999)}"), 0.07),
                filiere_label,
                1 if filiere == "GI" else 2,
                noisy_date(date(2024, 9, random.randint(1, 20))),
            ])

    # --- Bruit : doublons ---
    dup1 = list(rows[3]); dup1[5] = dup1[5]  # même étudiant, autre ligne
    dup2 = list(rows[20]); dup2[1] = dup2[1].upper()
    rows.append(dup1)
    rows.append(dup2)

    random.shuffle(rows)
    return rows


# --------------------------------------------------------------------------- #
# 2. Professeurs
# --------------------------------------------------------------------------- #
def build_professeurs() -> list[list]:
    rows = []
    for p in PROFESSEURS:
        rows.append([
            p["id"],
            noisy_name(p["nom"]),
            noisy_name(p["prenom"]),
            noisy_email(p["email"]),
            maybe_missing(noisy_tel(p["tel"]), 0.05),
            p["bureau"],
            p["modules"],
            p["statut"],
        ])
    # --- Bruit : doublon + module manquant ---
    dup = list(rows[2])
    rows.append(dup)
    rows[5][6] = ""  # modules manquants pour un prof
    return rows


# --------------------------------------------------------------------------- #
# 3. Modules et filières
# --------------------------------------------------------------------------- #
def build_modules() -> list[list]:
    rows = []
    for m in MODULES:
        filiere = m["filiere"]
        if random.random() < 0.35:
            filiere = FILIERES[0]["nom"] if filiere == "GI" else FILIERES[1]["nom"]
        rows.append([
            m["code"],
            noisy_name(m["intitule"]),
            filiere,
            m["semestre"],
            m["credits"],
            m["prof"],
            m["vh"],
        ])
    # --- Bruit : crédit manquant, doublon de code ---
    rows[7][4] = ""
    dup = list(rows[0])
    rows.append(dup)
    return rows


# --------------------------------------------------------------------------- #
# 4. Horaires d'enseignement
# --------------------------------------------------------------------------- #
def build_horaires() -> list[list]:
    rows = []
    for m in MODULES:
        # 2 créneaux par module
        for _ in range(2):
            jour = random.choice(JOURS)
            debut, fin = random.choice(CRENEAUX)
            d = date(2025, 1, 6) + timedelta(days=JOURS.index(jour))
            rows.append([
                m["code"],
                m["prof"],
                jour,
                debut,
                fin,
                random.choice(SALLES),
                m["semestre"],
            ])
    # --- Bruit : salle manquante, format horaire incohérent ---
    rows[4][5] = ""
    rows[9][3] = "8h30"
    return rows


# --------------------------------------------------------------------------- #
# 5. Calendrier des contrôles
# --------------------------------------------------------------------------- #
def build_controles() -> list[list]:
    rows = []
    for i, m in enumerate(MODULES):
        d = date(2025, 3, 10) + timedelta(days=i * 2)
        surveillants = [m["prof"]]
        autre = random.choice(PROFESSEURS)
        if autre["nom"] + " " + autre["prenom"] != m["prof"]:
            surveillants.append(f"{autre['prenom']} {autre['nom']}")
        rows.append([
            m["filiere"],
            m["code"],
            noisy_date(d),
            random.choice(["09:00", "11:00", "14:00"]),
            random.choice(SALLES),
            maybe_missing(" ; ".join(surveillants), 0.08),
        ])
    return rows


# --------------------------------------------------------------------------- #
# 6. Calendrier des examens
# --------------------------------------------------------------------------- #
def build_examens() -> list[list]:
    rows = []
    for i, m in enumerate(MODULES):
        d = date(2025, 6, 2) + timedelta(days=i)
        surveillants = [m["prof"]]
        autre = random.choice(PROFESSEURS)
        if autre["nom"] + " " + autre["prenom"] != m["prof"]:
            surveillants.append(f"{autre['prenom']} {autre['nom']}")
        rows.append([
            m["filiere"],
            m["code"],
            noisy_date(d),
            random.choice(["09:00", "11:00", "14:00"]),
            random.choice(SALLES),
            maybe_missing(" ; ".join(surveillants), 0.08),
        ])
    # --- Bruit : date d'examen incohérente ---
    rows[2][2] = "31/02/2025"
    return rows


# --------------------------------------------------------------------------- #
# 7. Notes
# --------------------------------------------------------------------------- #
def build_notes(etudiants: list[list]) -> list[list]:
    rows = []
    # On ne garde que les étudiants uniques (on repart des 32 de base)
    seen = set()
    for e in etudiants:
        cine = e[3]
        if cine in seen:
            continue
        seen.add(cine)
        filiere = str(e[7]).strip().upper()
        if filiere in ("GÉNIE INFORMATIQUE", "GÉNIE INFORMATIQUE"):
            filiere = "GI"
        if filiere.startswith("M"):
            filiere = "MSI"
        if filiere.startswith("G"):
            filiere = "GI"
        mods = [m for m in MODULES if m["filiere"] == filiere]
        for m in mods:
            cc = round(random.uniform(4, 19), 2)
            ex = round(random.uniform(3, 19), 2)
            finale = round(0.4 * cc + 0.6 * ex, 2)
            # --- Bruit ---
            if random.random() < 0.05:
                cc = ""            # note de contrôle manquante
            if random.random() < 0.04:
                ex = ""            # note d'examen manquante
            if random.random() < 0.03:
                finale = round(random.uniform(20.5, 28), 2)  # hors bornes
            if random.random() < 0.03:
                finale = -1                                   # hors bornes
            if cc != "" and ex != "" and random.random() < 0.85:
                finale = round(0.4 * cc + 0.6 * ex, 2)
            rows.append([
                cine,
                str(e[1]).strip(),
                str(e[2]).strip(),
                filiere,
                m["code"],
                cc,
                ex,
                finale,
                m["semestre"],
            ])
    return rows


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main() -> None:
    print("Génération des 7 fichiers Excel (système existant) ...\n")

    etudiants = build_etudiants()
    professeurs = build_professeurs()
    modules = build_modules()
    horaires = build_horaires()
    controles = build_controles()
    examens = build_examens()
    notes = build_notes(etudiants)

    write_sheet(DATA_DIR / "01_Etudiants.xlsx", "Etudiants",
                ["ID", "Nom", "Prénom", "CINE", "Date de naissance", "Email",
                 "Téléphone", "Filière", "Niveau", "Date inscription"], etudiants)

    write_sheet(DATA_DIR / "02_Professeurs.xlsx", "Professeurs",
                ["ID", "Nom", "Prénom", "Email", "Téléphone", "Bureau",
                 "Modules enseignés", "Statut"], professeurs)

    write_sheet(DATA_DIR / "03_Modules_Filieres.xlsx", "Modules",
                ["Code module", "Intitulé", "Filière", "Semestre", "Crédits",
                 "Professeur", "Volume horaire"], modules)

    write_sheet(DATA_DIR / "04_Horaires.xlsx", "Horaires",
                ["Module", "Professeur", "Jour", "Heure début", "Heure fin",
                 "Salle", "Semestre"], horaires)

    write_sheet(DATA_DIR / "05_Controles.xlsx", "Controles",
                ["Filière", "Module", "Date contrôle", "Heure", "Salle",
                 "Surveillants"], controles)

    write_sheet(DATA_DIR / "06_Examens.xlsx", "Examens",
                ["Filière", "Module", "Date examen", "Heure", "Salle",
                 "Surveillants"], examens)

    write_sheet(DATA_DIR / "07_Notes.xlsx", "Notes",
                ["CINE", "Nom", "Prénom", "Filière", "Module", "Note contrôle",
                 "Note examen", "Note finale", "Semestre"], notes)

    print("\nTerminé. Les fichiers sont dans le dossier 'data/'.")
    print("Rappel : ces fichiers contiennent volontairement du bruit "
          "(doublons, formats mixtes, valeurs manquantes / hors bornes).")


if __name__ == "__main__":
    main()
