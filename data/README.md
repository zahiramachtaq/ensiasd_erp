# Fichiers Excel du système existant

Ces 7 classeurs simulent la gestion actuelle de la scolarité de l'ENSIASD
Taroudant. Ils sont générés par `scripts/generate_data.py` et contiennent
**volontairement du bruit** :

- doublons (étudiants, professeur, module, notes) ;
- formats de dates mélangés (`2025-03-12`, `12/03/2025`, `12.03.2025`,
  `12 mars 2025`) ;
- téléphones sous plusieurs formats ;
- e-mails en majuscules, avec espaces, ou invalides ;
- noms en majuscules / avec espaces superflus ;
- valeurs manquantes (téléphone, e-mail, surveillants, salle, crédits) ;
- valeurs hors bornes (notes > 20, notes négatives) ;
- dates impossibles (`31/02/2025`) ;
- horaires mal formatés (`8h30`).

## Volumes

| Fichier | Lignes |
|---|---|
| `01_Etudiants.xlsx` | 34 (dont 2 doublons) |
| `02_Professeurs.xlsx` | 9 (dont 1 doublon) |
| `03_Modules_Filieres.xlsx` | 11 (dont 1 doublon) |
| `04_Horaires.xlsx` | 20 |
| `05_Controles.xlsx` | 10 |
| `06_Examens.xlsx` | 10 (dont 1 date invalide) |
| `07_Notes.xlsx` | 160 |

Ces données sont **fictives** et ne concernent aucune personne réelle.

Pour régénérer : `py -3 scripts/generate_data.py`
