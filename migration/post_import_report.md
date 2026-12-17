# Contrôle qualité post-import (Odoo 19)

Généré le 2026-12-17 16:46 sur la base `ensiasd` par `scripts/import_odoo.py`.

| Fichier | Modèle Odoo | Lignes | Importées | Rejetées |
|---|---|---:|---:|---:|
| Étudiants | `res.partner` | 32 | 32 | 0 |
| Professeurs | `hr.employee + res.users` | 8 | 8 | 0 |
| Modules | `slide.channel` | 10 | 10 | 0 |
| Horaires | `calendar.event (récurrent)` | 20 | 19 | 1 |
| Contrôles | `calendar.event` | 10 | 10 | 0 |
| Examens | `calendar.event` | 9 | 9 | 0 |
| Notes | `— (aucun modèle standard)` | 159 | 0 | 0 |

Notes : 159 lignes contrôlées, 17 incohérence(s).

## Anomalies détectées

| Fichier | Ligne / objet | Anomalie | Traitement |
|---|---|---|---|
| Professeurs | Nadia Chraibi | modules déclarés ∅ ≠ fichier Modules ['MSI102'] | fichier Modules retenu comme référence |
| Modules | MSI103 | intitulé en majuscules « ERP ET INTÉGRATION » | casse normalisée |
| Modules | MSI103 | crédits = 0 (valeur manquante remplacée) | à compléter par la scolarité |
| Horaires | ligne 11 | GI105 Lundi 08:30–17:15 : séance de 8.75 h | non importée, à valider par le planning |
| Contrôles | ligne 5 | GI104 le 16/03/2025 (dimanche) | importée, à confirmer |
| Contrôles | ligne 5 | GI104 : surveillant en double (Salma Idrissi) | dédoublonné, 2e surveillant à affecter |
| Contrôles | ligne 7 | MSI101 : surveillant en double (Mohamed Alaoui) | dédoublonné, 2e surveillant à affecter |
| Contrôles | ligne 8 | MSI102 le 22/03/2025 (samedi) | importée, à confirmer |
| Contrôles | ligne 10 | MSI104 : surveillant en double (Imane Berrada) | dédoublonné, 2e surveillant à affecter |
| Examens | ligne 3 | GI102 : aucun surveillant | à affecter |
| Examens | ligne 6 | MSI101 le 07/06/2025 (samedi) | importée, à confirmer |
| Examens | ligne 7 | MSI102 le 08/06/2025 (dimanche) | importée, à confirmer |
| Notes | ligne 10 | B217208 GI105 : note manquante (CC=∅, EX=12.5) | à compléter par le professeur |
| Notes | ligne 13 | B652735 GI103 : note manquante (CC=∅, EX=11.22) | à compléter par le professeur |
| Notes | ligne 15 | B652735 GI105 : note manquante (CC=16.28, EX=∅) | à compléter par le professeur |
| Notes | ligne 24 | F989177 GI104 : note manquante (CC=∅, EX=18.2) | à compléter par le professeur |
| Notes | ligne 29 | B485654 MSI104 : note manquante (CC=15.9, EX=∅) | à compléter par le professeur |
| Notes | ligne 41 | E600912 GI101 : note manquante (CC=18.02, EX=∅) | à compléter par le professeur |
| Notes | ligne 72 | G782615 GI102 : note manquante (CC=∅, EX=4.95) | à compléter par le professeur |
| Notes | ligne 94 | D408104 MSI104 : note manquante (CC=∅, EX=11.57) | à compléter par le professeur |
| Notes | ligne 98 | A807008 GI103 : note manquante (CC=∅, EX=8.07) | à compléter par le professeur |
| Notes | ligne 116 | B917849 GI101 : note manquante (CC=∅, EX=12.28) | à compléter par le professeur |
| Notes | ligne 118 | B917849 GI103 : note manquante (CC=7.33, EX=∅) | à compléter par le professeur |
| Notes | ligne 128 | C625108 GI103 : note manquante (CC=∅, EX=11.4) | à compléter par le professeur |
| Notes | ligne 133 | C510316 GI103 : note manquante (CC=6.79, EX=∅) | à compléter par le professeur |
| Notes | ligne 134 | C510316 GI104 : note manquante (CC=∅, EX=13.45) | à compléter par le professeur |
| Notes | ligne 144 | B837019 GI104 : note manquante (CC=4.29, EX=∅) | à compléter par le professeur |
| Notes | ligne 148 | C297579 MSI103 : note manquante (CC=8.28, EX=∅) | à compléter par le professeur |
| Notes | ligne 150 | C297579 MSI105 : note manquante (CC=∅, EX=7.55) | à compléter par le professeur |
