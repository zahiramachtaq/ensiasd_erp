# Projet ERP — Système de gestion de l'ENSIASD Taroudant

Projet de fin de module **ERP** : migration des fichiers Excel de l'ENSIASD
Taroudant vers **Odoo 19 Community**, avec un **module personnalisé de résumé
de cours par intelligence artificielle**.

## Contenu du dépôt

```
.
├── Projets.pdf                     # Énoncé du projet
├── README.md                       # Ce fichier
├── requirements.txt                # Dépendances Python (scripts)
├── docker-compose.yml              # Odoo 19 + PostgreSQL 16
├── odoo.conf                       # Configuration Odoo (Docker)
│
├── data/                           # 7 fichiers Excel du "système existant"
│   ├── 01_Etudiants.xlsx
│   ├── 02_Professeurs.xlsx
│   ├── 03_Modules_Filieres.xlsx
│   ├── 04_Horaires.xlsx
│   ├── 05_Controles.xlsx
│   ├── 06_Examens.xlsx
│   └── 07_Notes.xlsx
│
├── scripts/
│   ├── generate_data.py            # Génère les 7 Excel avec du bruit réaliste
│   ├── clean_and_export.py         # Nettoyage + CSV prêts pour Odoo + rapport qualité
│   └── build_report.py             # Markdown -> HTML imprimable
│
├── migration/
│   ├── clean/                      # CSV nettoyés (import Odoo)
│   ├── rejected/                   # Lignes rejetées
│   └── quality_report.md           # Rapport de qualité généré
│
├── addons/
│   └── ensiasd_course_summary/     # Module Odoo 19 personnalisé (IA)
│
└── report/
    ├── RAPPORT_ERP_ENSIASD.md      # Rapport source (français)
    ├── rapport.html                # Version imprimable
    └── RAPPORT_ERP_ENSIASD.pdf     # PDF généré (16 pages)
```

## Démarrage rapide

### 1. Lancer Odoo + PostgreSQL

```bash
docker compose up -d
```

Ouvrir http://localhost:8069, créer une base de données.

### 2. Installer le module

**Apps** → *Mettre à jour la liste des applications* → rechercher **ENSIASD**
→ *Installer*.

### 3. Configurer l'IA (optionnel mais recommandé)

- **Ollama (local, gratuit)** : installer https://ollama.com, puis
  `ollama pull llama3.1`. Dans Odoo : **ENSIASD ▸ Configuration ▸ Paramètres IA**
  → Fournisseur = *Ollama*, URL = `http://localhost:11434/v1`, modèle = `llama3.1`.
- **Sans rien installer** : choisir *Mode démonstration* (résumé extractif).
- **OpenAI / Groq** : renseigner la clé API.

### 4. Régénérer les données et la migration

```bash
py -3 -m pip install -r requirements.txt
py -3 scripts/generate_data.py
py -3 scripts/clean_and_export.py
py -3 scripts/build_report.py
```

## Ce qui est livré

| Livrable demandé | Statut | Emplacement |
|---|---|---|
| 7 fichiers Excel bruités | ✅ | `data/` |
| Nettoyage + contrôle qualité | ✅ | `scripts/clean_and_export.py`, `migration/` |
| Rapport de qualité (rejets/corrections) | ✅ | `migration/quality_report.md` |
| Module Odoo personnalisé + IA | ✅ | `addons/ensiasd_course_summary/` |
| Rôles et droits (étudiant/prof/admin) | ✅ | `security/` |
| Tests automatisés | ✅ | `addons/.../tests/` |
| Configuration Docker Odoo 19 | ✅ | `docker-compose.yml` |
| Rapport PDF ≤ 25 pages | ✅ (16 p.) | `report/RAPPORT_ERP_ENSIASD.pdf` |

## À compléter par le trinôme

- Remplacer `[Membre 1/2/3]`, `[Nom de l'encadrant]`, `[Date]` dans le rapport.
- Ajouter les **captures d'écran** (Figures 1 à 9) après installation.
- Mettre le vrai **lien du dépôt** GitHub.
- Renseigner la **répartition réelle du travail** (Annexe A).
- Remplir la grille d'évaluation réelle des résumés IA (section 4.6).

## Choix techniques justifiés

- **Odoo 19 Community** : open source, extensible, rôles fins.
- **PostgreSQL 16** : base robuste et standard.
- **Module IA agnostique** : protocole OpenAI → bascule Ollama/OpenAI/Groq
  par simple paramètre.
- **Ollama par défaut** : gratuit, local, confidentiel.
