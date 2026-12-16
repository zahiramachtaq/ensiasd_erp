# Migration des données

Ce dossier contient le résultat du nettoyage des 7 fichiers Excel.

## Contenu

- `clean/` : CSV **nettoyés**, prêts à être importés dans Odoo.
  - `etudiants.csv`
  - `professeurs.csv`
  - `modules.csv`
  - `horaires.csv`
  - `controles.csv`
  - `examens.csv`
  - `notes.csv`
- `rejected/` : lignes **rejetées**, avec la raison du rejet.
- `quality_report.md` : rapport de qualité complet (synthèse, corrections,
  rejets).

## Régénérer

```bash
py -3 scripts/clean_and_export.py
```

## Règles appliquées

| Étape | Détail |
|---|---|
| Noms | `strip`, espaces multiples, casse « Title Case » |
| E-mails | minuscules, validation du format |
| Téléphones | chiffres uniquement, format `0XXXXXXXXX` |
| Dates | multi-formats + validation réelle (rejet de `31/02`) |
| Filières | normalisation `GI` / `MSI` |
| Doublons | CINE, e-mail, code module, code professeur |
| Notes | `0 ≤ note ≤ 20`, recalcul `0,4·CC + 0,6·EX` |

## Mapping vers Odoo

| CSV | Modèle Odoo cible |
|---|---|
| `etudiants.csv` | `res.partner` (ou modèle étudiant custom) |
| `professeurs.csv` | `hr.employee` / `res.users` |
| `modules.csv` | module custom `ensiasd.module` |
| `horaires.csv` | `calendar.event` |
| `controles.csv` | `calendar.event` (type contrôle) |
| `examens.csv` | `calendar.event` (type examen) |
| `notes.csv` | module custom `ensiasd.grade` |

L'import se fait via **Odoo ▸ Importer** sur chaque modèle cible, en associant
les colonnes du CSV aux champs du modèle.
