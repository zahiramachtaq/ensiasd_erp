# Rapport de qualité des données — Migration ENSIASD

> Généré automatiquement par `scripts/clean_and_export.py`.

## Synthèse

| Fichier | Lignes lues | Lignes retenues | Corrections | Lignes rejetées |
|---|---:|---:|---:|---:|
| 01_Etudiants | 34 | 32 | 22 | 2 |
| 02_Professeurs | 9 | 8 | 1 | 1 |
| 03_Modules_Filieres | 11 | 10 | 1 | 1 |
| 04_Horaires | 20 | 20 | 2 | 0 |
| 05_Controles | 10 | 10 | 0 | 0 |
| 06_Examens | 10 | 9 | 1 | 1 |
| 07_Notes | 160 | 159 | 1 | 1 |
| **Total** | **254** | **248** | **28** | **6** |

## Détail des corrections

### 01_Etudiants

| Ligne | Champ | Avant | Après | Raison |
|---:|---|---|---|---|
| 2 | Nom/Prénom | `MANSOURI/YASSINE` | `Mansouri/Yassine` | normalisation |
| 3 | Nom/Prénom | ` Ouazzani  / Imane  ` | `Ouazzani/Imane` | normalisation |
| 4 | Nom/Prénom | `Cherkaoui/ Reda  ` | `Cherkaoui/Reda` | normalisation |
| 5 | Nom/Prénom | ` Saidi  /OTHMANE` | `Saidi/Othmane` | normalisation |
| 6 | Nom/Prénom | `EL AMRANI/ Reda  ` | `El Amrani/Reda` | normalisation |
| 8 | Nom/Prénom | `ALAOUI/AYOUB` | `Alaoui/Ayoub` | normalisation |
| 10 | Nom/Prénom | `ALAOUI/Rim` | `Alaoui/Rim` | normalisation |
| 12 | Nom/Prénom | ` Haddadi  /NOUR` | `Haddadi/Nour` | normalisation |
| 13 | Nom/Prénom | `ZEROUAL/Hajar` | `Zeroual/Hajar` | normalisation |
| 14 | Nom/Prénom | `BENALI/RIM` | `Benali/Rim` | normalisation |
| 15 | Nom/Prénom | `Mansouri/ Zakaria  ` | `Mansouri/Zakaria` | normalisation |
| 17 | Nom/Prénom | ` Rachidi  /SOUFIANE` | `Rachidi/Soufiane` | normalisation |
| 18 | Nom/Prénom | `Benali/ Soufiane  ` | `Benali/Soufiane` | normalisation |
| 19 | Nom/Prénom | `EL FASSI/SOFIA` | `El Fassi/Sofia` | normalisation |
| 22 | Nom/Prénom | `Bouzidi/ Rim  ` | `Bouzidi/Rim` | normalisation |
| 23 | Nom/Prénom | `Chraibi/YASSINE` | `Chraibi/Yassine` | normalisation |
| 24 | Nom/Prénom | `Saidi/HAJAR` | `Saidi/Hajar` | normalisation |
| 25 | Nom/Prénom | ` Haddadi  /NOUR` | `Haddadi/Nour` | normalisation |
| 26 | Nom/Prénom | `ALAOUI/ Chaimae  ` | `Alaoui/Chaimae` | normalisation |
| 27 | Nom/Prénom | `CHRAIBI/MERYEM` | `Chraibi/Meryem` | normalisation |
| 28 | Nom/Prénom | `RACHIDI/ILYAS` | `Rachidi/Ilyas` | normalisation |
| 30 | Nom/Prénom | ` Berrada  /ACHRAF` | `Berrada/Achraf` | normalisation |

### 02_Professeurs

| Ligne | Champ | Avant | Après | Raison |
|---:|---|---|---|---|
| 7 | Modules enseignés | `` | `(à affecter)` | valeur manquante |

### 03_Modules_Filieres

| Ligne | Champ | Avant | Après | Raison |
|---:|---|---|---|---|
| 9 | Crédits | `` | `0` | valeur manquante -> 0 (à compléter) |

### 04_Horaires

| Ligne | Champ | Avant | Après | Raison |
|---:|---|---|---|---|
| 6 | Salle | `` | `À définir` | valeur manquante |
| 11 | Heure début | `8h30` | `08:30` | format horaire normalisé |

### 06_Examens

| Ligne | Champ | Avant | Après | Raison |
|---:|---|---|---|---|
| 3 | Surveillants | `` | `(à affecter)` | valeur manquante |

### 07_Notes

| Ligne | Champ | Avant | Après | Raison |
|---:|---|---|---|---|
| 146 | Note finale | `27.87` | `15.01` | recalculée = 0,4*CC + 0,6*EX |

## Lignes rejetées

### 01_Etudiants

| Ligne source | Raison | Valeurs |
|---:|---|---|
| 31 | Doublon CINE B837019 | Berrada / Achraf / B837019 |
| 33 | Doublon CINE B485654 | Tazi / Sara / B485654 |

### 02_Professeurs

| Ligne source | Raison | Valeurs |
|---:|---|---|
| 10 | Doublon professeur | Ouazzani / Youssef / y.ouazzani@ensiasd.ma |

### 03_Modules_Filieres

| Ligne source | Raison | Valeurs |
|---:|---|---|
| 12 | Doublon module GI101 | GI101 / Programmation Python |

### 06_Examens

| Ligne source | Raison | Valeurs |
|---:|---|---|
| 4 | Date invalide: '31/02/2025' | GI103 / 31/02/2025 |

### 07_Notes

| Ligne source | Raison | Valeurs |
|---:|---|---|
| 5 | Note finale hors bornes et non recalculable | C146794 / MSI104 / -1 |
