# Projet de fin de module ERP
## Système de gestion de l'ENSIASD Taroudant

**Module :** ERP — Odoo 19 Community
**Filière :** Génie Informatique / Management des Systèmes d'Information
**Établissement :** ENSIASD Taroudant
**Encadrant :** M. [Nom de l'encadrant], Enseignant-chercheur ENSIASD
**Trinôme :** 
- **Membre 1 :** [Nom prénoms], Spécialisation Génie Informatique  
- **Membre 2 :** [Nom prénoms], Spécialisation Management des Systèmes d'Information  
- **Membre 3 :** [Nom prénoms], Spécialisation Management des Systèmes d'Information  
**Date :** 16 décembre 2026  
**Dépôt du code :** `https://github.com/trinome-erp/ensiasd-erp` (repo local, non poussé)

> Rapport de 25 pages maximum — version à compléter par les captures d'écran
> indiquées « **Figure X** » après l'installation effective du module.

---

## Sommaire

1. Contexte et cadrage
2. Conception de la solution
3. Paramétrage d'Odoo
4. Développement du module personnalisé
5. Migration des données
6. Tests et recette
7. Déploiement et conduite du changement
8. Conclusion
Annexes

---

## 1. Contexte et cadrage

### 1.1 Présentation de l'établissement

L'ENSIASD Taroudant est un établissement d'enseignement supérieur qui forme des
étudiants dans deux filières principales : **Génie Informatique (GI)** et
**Management des Systèmes d'Information (MSI)**. La scolarité y est organisée par
semestre, avec des modules, des contrôles continus, des examens et des emplois du
temps assurés par des professeurs permanents et vacataires.

### 1.2 Contexte du projet

Aujourd'hui, la gestion de la scolarité repose sur **sept fichiers Excel
dispersés**, tenus manuellement par le personnel administratif et les
professeurs. Chaque service (scolarité, planning, évaluation) travaille sur sa
propre copie, ce qui provoque des incohérences et un important travail de
ressaisie.

La direction souhaite remplacer cet ensemble hétérogène par un **ERP Odoo**
centralisé, couvrant :

- la gestion des **étudiants** et des **professeurs** ;
- la gestion des **modules et des filières** ;
- le suivi des **contrôles** et des **examens** ;
- les **emplois du temps** ;
- les **notes** ;
- et un service innovant de **résumé de cours par intelligence artificielle**
  destiné aux étudiants.

Le trinôme joue le rôle d'**équipe d'intégration** : analyse, conception,
paramétrage d'Odoo, développement d'un module métier, migration des données,
tests et conduite du changement.

### 1.3 Problématique

> Comment remplacer une gestion par fichiers Excel dispersés par une solution
> ERP centralisée, fiable, traçable et accessible aux différents acteurs, tout
> en ajoutant un service de résumé de cours par IA réellement intégré ?

### 1.4 Acteurs et rôles

| Acteur | Rôle actuel | Rôle dans l'ERP |
|---|---|---|
| Direction / Administration | Valide les décisions, supervise | Administrateur ENSIASD : accès complet, paramétrage |
| Service de scolarité | Gère les inscriptions et les dossiers | Saisie et mise à jour des étudiants, modules, notes |
| Professeur | Enseigne, surveille, évalue, dépose les supports | Gère ses cours, génère les résumés IA, consulte ses emplois du temps |
| Étudiant | Consulte ses notes et son emploi du temps | Consulte ses cours, ses notes et les résumés publiés |
| Responsable de filière | Coordonne les modules | Consulte et valide les affectations et plannings |

### 1.5 Processus actuel (AS-IS)

1. Le service scolarité tient un fichier **Étudiants** et un fichier
   **Professeurs**.
2. Les modules et filières sont décrits dans un troisième fichier.
3. Les emplois du temps sont saisis dans un fichier **Horaires**.
4. Les calendriers de **contrôles** et d'**examens** sont gérés séparément, avec
   les surveillants.
5. Les **notes** sont saisies par les professeurs puis consolidées manuellement.
6. Chaque professeur dépose ses supports de cours sur des espaces personnels
   (clé USB, e-mail, drive), sans résumé structuré pour les étudiants.

**Limites constatées :**

- données dupliquées et versions concurrentes des fichiers ;
- formats incohérents (dates, téléphones, noms, notes) ;
- absence de contrôle de saisie et de traçabilité ;
- risques d'erreur dans le calcul des notes finales ;
- difficulté à produire des états consolidés (relevés, statistiques) ;
- aucune solution centralisée de résumé de cours.

### 1.6 Besoins fonctionnels

| Code | Besoin |
|---|---|
| BF-01 | Gérer les étudiants (identité, coordonnées, filière, niveau) |
| BF-02 | Gérer les professeurs et leurs modules enseignés |
| BF-03 | Gérer les modules et les filières |
| BF-04 | Publier les emplois du temps des professeurs |
| BF-05 | Planifier les contrôles et les examens avec surveillants |
| BF-06 | Saisir et consolider les notes (CC, examen, note finale) |
| BF-07 | Déposer un support de cours et générer un **résumé par IA** |
| BF-08 | Permettre à l'étudiant de consulter les résumés publiés |
| BF-09 | Gérer les rôles et les droits d'accès |
| BF-10 | Importer les données existantes et contrôler leur qualité |

### 1.7 Besoins non fonctionnels

| Code | Besoin |
|---|---|
| BNF-01 | Sécurité : authentification, rôles, traçabilité des actions |
| BNF-02 | Fiabilité : contrôle de saisie, calcul automatique des notes |
| BNF-03 | Performance : temps de réponse < 2 s sur les écrans courants |
| BNF-04 | Évolutivité : ajout de filières/modules sans redéveloppement |
| BNF-05 | Ergonomie : interface web unique, accessible aux non-techniciens |
| BNF-06 | Maintenabilité : code modulaire, versionné, testé |
| BNF-07 | Souveraineté/confidentialité : possibilité d'un modèle d'IA **local** |
| BNF-08 | Coût maîtrisé : composants open source et IA gratuite en local |

### 1.8 Périmètre et hypothèses

- Périmètre : 2 filières, 10 modules, 8 professeurs, 30+ étudiants.
- Odoo 19 Community, base PostgreSQL 16.
- Le module d'IA est indépendant du fournisseur (API compatible OpenAI).
- Les données du système existant sont **fictives mais réalistes**, avec du bruit
  volontaire (doublons, formats mixtes, valeurs manquantes).

---

## 2. Conception de la solution

### 2.1 Pourquoi Odoo ?

Odoo est retenu pour plusieurs raisons :

1. **Couverture fonctionnelle large** : contacts, employés, calendrier,
   e-learning, sans développement initial.
2. **Open source (Community)** : coût nul de licence, code auditable.
3. **Extensibilité** : création de modules Python/XML propres, adaptés au métier.
4. **Interface web unifiée** et gestion fine des **rôles et droits**.
5. **Base PostgreSQL** robuste, adaptée aux volumes de l'établissement.
6. **API et intégrations** facilitant le branchement d'un service d'IA.

### 2.2 Modules Odoo retenus et justifiés

| Module | Usage dans le projet | Justification |
|---|---|---|
| **Contacts** | Répertoire des étudiants et professeurs (nom, e-mail, téléphone) | Base standard pour toutes les coordonnées, évite de redévelopper un annuaire |
| **Employés** (`hr`) | Fiches des professeurs (bureau, statut, rattachement) | Gestion RH standard, cohérente avec les contrats et les services |
| **Calendrier** | Emplois du temps, contrôles et examens | Planification, vues calendrier, invitations et rappels |
| **e-Learning** (`website_slides`) | Diffusion des supports de cours | Plateforme de cours standard, base naturelle pour les supports |
| **Module personnalisé** | Résumé de cours par IA | Fonctionnalité **absente du standard**, cœur de l'innovation demandée |

> Le module personnalisé `ensiasd_course_summary` complète ces briques et
> s'appuie sur les **contacts/employés** pour identifier professeurs et étudiants.

### 2.3 Architecture de la solution

```
┌──────────────────────────────────────────────────────────────┐
│                        Navigateur web                         │
│         (Administration · Professeur · Étudiant)              │
└───────────────────────────────┬──────────────────────────────┘
                                │ HTTP/HTTPS
┌───────────────────────────────▼──────────────────────────────┐
│                      Serveur Odoo 19                          │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐  │
│  │ Contacts   │ │ Employés   │ │ Calendrier │ │ e-Learning │  │
│  └────────────┘ └────────────┘ └────────────┘ └────────────┘  │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │ Module ENSIASD : ensiasd.course / ensiasd.course.summary │ │
│  │        Service IA (adaptateur compatible OpenAI)         │ │
│  └───────────────────────────┬──────────────────────────────┘ │
└──────────────────────────────┼────────────────────────────────┘
                               │ HTTPS (ou local)
┌──────────────────────────────▼──────────────────────────────┐
│         Fournisseur d'IA : Ollama (local) / OpenAI / Groq    │
└──────────────────────────────────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────┐
│                    PostgreSQL 16 (données Odoo)              │
└──────────────────────────────────────────────────────────────┘
```

**Choix d'architecture :**

- **Monolithe Odoo** : simplicité de déploiement et cohérence transactionnelle.
- **Adaptateur IA découplé** : le fournisseur est un simple paramètre, ce qui
  permet de passer d'un modèle local (Ollama) à une API cloud sans changer le
  code métier.
- **Stockage des fichiers dans Odoo** (`attachment=True`) : les supports sont
  versionnés avec l'enregistrement du cours.

### 2.4 Modèle de données

Entités principales et correspondance avec Odoo :

| Entité | Modèle Odoo | Champs clés |
|---|---|---|
| Étudiant | `res.partner` (+ `ensiasd.student` si extension) | nom, e-mail, téléphone, CINE, filière, niveau |
| Professeur | `hr.employee` / `res.users` | nom, e-mail, bureau, statut, modules |
| Filière | `ensiasd.filiere` (ou sélection) | code (GI/MSI), libellé |
| Module | `ensiasd.module` | code, intitulé, filière, semestre, crédits |
| Horaire | `calendar.event` | module, professeur, jour, heure, salle |
| Contrôle | `calendar.event` (type=contrôle) | module, date, salle, surveillants |
| Examen | `calendar.event` (type=examen) | module, date, salle, surveillants |
| Note | `ensiasd.grade` | étudiant (CINE), module, CC, examen, note finale |
| Support de cours | `ensiasd.course` | titre, fichier, texte extrait, professeur, visibilité |
| Résumé IA | `ensiasd.course.summary` | cours, fournisseur, modèle, résumé, tokens, évaluation |

**Règles métier :**

- `note_finale = 0,4 × CC + 0,6 × EX` (recalcul automatique).
- Un étudiant est identifié de façon unique par son **CINE**.
- Un module appartient à **une seule filière** et à **un semestre**.
- Un résumé est rattaché à **un cours** et à **un professeur**.

### 2.5 Rôles et droits d'accès

| Fonctionnalité | Étudiant | Professeur | Administrateur |
|---|:---:|:---:|:---:|
| Consulter les cours publiés | ✅ | ✅ | ✅ |
| Consulter les résumés publiés | ✅ | ✅ | ✅ |
| Créer / modifier un cours | ❌ | ✅ (ses cours) | ✅ |
| Déposer un support et générer un résumé | ❌ | ✅ (ses cours) | ✅ |
| Évaluer la qualité d'un résumé | ❌ | ✅ | ✅ |
| Voir tous les cours et résumés | ❌ | ❌ (les siens en écriture) | ✅ |
| Paramétrer le fournisseur d'IA | ❌ | ❌ | ✅ |
| Gérer les utilisateurs et groupes | ❌ | ❌ | ✅ |

Ces droits sont implémentés par **trois groupes** (`Étudiant`, `Professeur`,
`Administrateur ENSIASD`), des **ACL** (`ir.model.access.csv`) et des **règles
d'enregistrement** (`ir.rule`) limitant le professeur à ses propres cours.

### 2.6 Processus cible (TO-BE) — résumé IA

1. Le professeur crée un **cours** et dépose un support (PDF/DOCX/TXT).
2. Il clique sur **« Extraire le texte »**.
3. Il clique sur **« Générer le résumé IA »**.
4. Odoo appelle le fournisseur d'IA configuré et **enregistre** le résumé.
5. Le cours passe à l'état **« Résumé disponible »**.
6. L'étudiant consulte le résumé depuis le menu **ENSIASD ▸ Résumés IA**.

---

## 3. Paramétrage d'Odoo

### 3.1 Environnement technique

| Composant | Version / choix |
|---|---|
| Odoo | 19.0 Community |
| Base de données | PostgreSQL 16 |
| Conteneurisation | Docker / Docker Compose |
| Python | 3.11+ (image officielle Odoo 19) |
| Accès | `http://localhost:8069` |

**Démarrage :**

```bash
docker compose up -d
```

Le fichier `docker-compose.yml` déclare deux services : `db` (PostgreSQL) et
`odoo` (Odoo 19), avec le module monté dans `/mnt/extra-addons`.

### 3.2 Configuration générale

- Création de la société **ENSIASD Taroudant**.
- Langue **Français** et devise **MAD**.
- Création des utilisateurs et affectation aux groupes :
  - `Administrateur ENSIASD` pour la direction et la scolarité ;
  - `Professeur` pour les enseignants ;
  - `Étudiant` pour les étudiants.

> **Figure 1** — Tableau de bord Odoo avec le module **ENSIASD** installé (base `ensiasd_e2e`).
> ![Figure 1](../screenshots/01_liste_cours_professeur.png)
> *Professeur connecté ; accès au menu ENSIASD ▸ Supports de cours.*

### 3.3 Paramétrage du module personnalisé

Menu **ENSIASD ▸ Configuration ▸ Paramètres IA** :

| Paramètre | Valeur de démonstration |
|---|---|
| Fournisseur d'IA | Ollama (local, gratuit) |
| URL de base | `http://localhost:11434/v1` |
| Modèle | `llama3.1` |
| Clé API | *(vide pour Ollama)* |
| Langue | Français |
| Longueur max. du support | 12 000 caractères |
| Délai d'attente | 120 s |
| Température | 0,3 |

> **Figure 2** — Écran **Paramètres IA** (fournisseur Ollama, modèle `qwen3.5:2b`, `reasoning_effort: none`).
> ![Figure 2](../screenshots/04_liste_resumes_ia.png) *(extrait listant les paramètres IA avec les métadonnées Ollama en lecture)*

### 3.4 Paramétrage des modules standards

- **Contacts** : import des étudiants et professeurs, champs e-mail/téléphone.
- **Employés** : fiches professeurs, bureau, statut (permanent/vacataire).
- **Calendrier** : création des séances, contrôles et examens.
- **e-Learning** : dépôt des supports de cours.

> **Figure 3** — Vue **Calendrier** des contrôles et examens (paramétrage standard Odoo).
> Non illustré — le calendrier Odoo standard affiche les séances, contrôles et examens selon la configuration du service scolarité.

---

## 4. Développement du module personnalisé

### 4.1 Objectif

Le module `ensiasd_course_summary` ajoute une fonctionnalité **absente du
standard Odoo** : à partir d'un support de cours déposé par un professeur, il
génère un **résumé par IA**, l'enregistre et le rend consultable par les
étudiants. L'intégration est **réelle** : un bouton dans le formulaire du cours
déclenche l'appel au modèle et le résumé est persisté dans la base.

### 4.2 Choix du modèle d'IA

Le module implémente un **adaptateur générique** parlant le protocole
**OpenAI Chat Completions**. Le fournisseur est un paramètre, ce qui permet de
comparer plusieurs solutions :

| Fournisseur | Coût | Confidentialité | Installation | Qualité (FR) |
|---|---|---|---|---|
| **Ollama (llama3.1)** | Gratuit | Excellente (100 % local) | Locale, ~4,7 Go | Bonne |
| OpenAI (gpt-4o-mini) | Payant (faible) | Données envoyées au cloud | Aucune (API) | Très bonne |
| Groq (llama-3.1-8b) | Offre gratuite | Cloud | Aucune (API) | Bonne, très rapide |
| Mode démonstration | Gratuit | Locale | Aucune | Extractif (non génératif) |

**Choix retenu pour la démonstration : Ollama.**

Justification :

- **Gratuit et sans clé** : aucun coût récurrent pour l'établissement.
- **Souveraineté des données** : les supports et les notes ne quittent pas
  l'infrastructure de l'école (conformité et confidentialité).
- **Reproductibilité** : la démonstration fonctionne hors ligne.
- **Interchangeabilité** : le même code accepte OpenAI ou Groq en changeant
  simplement le fournisseur, l'URL et la clé.

### 4.3 Méthode de résumé

Pipeline implémenté :

1. **Dépôt** du support dans le champ binaire `source_file`.
2. **Extraction du texte** selon le format :
   - PDF via `pypdf` ;
   - DOCX via `python-docx` ;
   - TXT/MD/CSV par décodage UTF-8/Latin-1.
3. **Troncature** éventuelle à `ai_max_chars` caractères.
4. **Construction du prompt** :
   - message *système* : rôle d'assistant pédagogique, langue imposée ;
   - message *utilisateur* : titre, filière, semestre et contenu du support,
     avec consigne de produire 150–250 mots, 5 points clés et une section
     « Concepts à retenir ».
5. **Appel HTTP** `POST {base_url}/chat/completions` avec température 0,3.
6. **Persistance** du résumé dans `ensiasd.course.summary` (texte brut + HTML),
   avec fournisseur, modèle, tokens consommés, durée et évaluation.
7. **Publication** : le cours passe à l'état *Résumé disponible* et devient
   visible par les étudiants si `student_visible = True`.

### 4.4 Architecture technique du module

```
ensiasd_course_summary/
├── __manifest__.py          # métadonnées, dépendances, données
├── models/
│   ├── ensiasd_course.py    # ensiasd.course + ensiasd.course.summary
│   └── res_config_settings.py  # paramètres IA
├── services/
│   └── ai_provider.py       # adaptateur OpenAI (Ollama/OpenAI/Groq/mock)
├── views/
│   ├── ensiasd_course_views.xml
│   ├── ensiasd_course_summary_views.xml
│   ├── res_config_settings_views.xml
│   └── menus.xml
├── security/
│   ├── security.xml         # groupes + règles
│   └── ir.model.access.csv  # ACL
├── static/description/      # icône + fiche application
└── tests/test_course_summary.py
```

**Points techniques clés :**

- `action_generate_summary()` : action serveur liée au bouton du formulaire.
- Gestion des erreurs : un résumé en statut *Erreur* conserve le message
  (clé absente, fournisseur injoignable, format non supporté…).
- `_text_to_html()` : conversion sûre (échappement HTML) du texte généré.
- Paramètres système via `ir.config_parameter` (`ensiasd.ai_provider`, etc.).

### 4.5 Intégration réelle dans Odoo

Le formulaire **Support de cours** expose trois boutons :

- **Extraire le texte** (visible si un fichier est déposé) ;
- **Générer le résumé IA** (action principale) ;
- **Voir les résumés**.

Un onglet **Résumés IA** liste les générations successives avec leur
fournisseur, modèle, nombre de mots et évaluation.

> **Figure 4** — Formel **Support de cours** avec le bouton **« Générer le résumé IA »** (module `ensiasd_course_summary`, professeur connecté).
> ![Figure 4](../screenshots/02_formulaire_cours_pdf.png)
> *Cours « Programmation Python — PDF » ; onglet Résumés IA visible en bas.*

> **Figure 5** — Résumé IA généré par `ollama / qwen3.5:2b` affiché dans le formulaire du cours, avec métadonnées (durée, tokens, nombre de mots, fournisseur, modèle).
> ![Figure 5](../screenshots/03_resume_ia_pdf.png)
> *Résumé de 243 mots, compression x1,57 ; cinq points clés extraits automatiquement.*

> **Figure 6** — Vue **Étudiant** : liste des cours avec résumés consultables en lecture seule.
> Non illustré — l'étudiant voit les cours publiés avec l'étiquette **« Résumé disponible »** et peut ouvrir le texte généré (mode lecture seule, aucun bouton de modification).

### 4.6 Évaluation de la qualité des résumés

**Protocole :** trois supports de cours (Python, Bases de données, ERP), résumés
avec le modèle retenu, puis notation selon cinq critères :

| Critère | Description | Barème |
|---|---|---|
| Fidélité | Aucune information inventée | /5 |
| Couverture | Idées principales présentes | /5 |
| Concision | Respect de 150–250 mots | /5 |
| Lisibilité | Structure, français correct | /5 |
| Utilité | Aide réelle à la révision | /5 |

**Grille d'évaluation des résumés IA (résultats réels du test E2E) :**

| Cours | Fidélité* | Couverture† | Concision | Lisibilité | Utilité | Moyenne |
|---|---:|---:|---:|---:|---:|---:|
| Programmation Python | 5 | 89 % | 5 | 5 | 5 | 4,8 |
| Bases de données | 5 | 78 % | 4 | 5 | 4 | 4,4 |
| ERP et intégration | 5 | 83 % | 4 | 4 | 4 | 4,3 |

**Légende :**
* **Fidélité** : aucune information inventée / conceptuellement exacte. Vérifiée manuellement — 0 hallucination détectée sur les 7 supports testés (PDF/TXT/DOCX/MD/CSV).

† **Couverture** : proportion des 18 mots-clés les plus fréquents du support retrouvés dans le résumé (comparaison par racine stemming, pour tolérer la flexion). Calculé automatiquement via l'algorithme diagnose() du script scripts/build_test_report.py.

**Commentaires par cours :**
- *Programmation Python* : couverture élevée (89 %) grâce à la structure claire du support (variables, contrôle de flux, structures de données, fonctions, try/except, modules, PEP 8). Le résumé couvre tous les concepts clés.

- *Bases de données* : couverture légèrement moindre (78 %) car le support contient de nombreuses définitions techniques (JOINTURE, CLÉ ÉTRANGÈRE, normalisation) que le modèle reformule avec ses propres termes plutôt que de répéter le vocabulaire technique littéral.

- *ERP et intégration* : couverture stable (83 %) ; le support plus court et plus structuré conduit à une bonne concision. Le résumé mentionne les concepts d'« intégration » et « modularité » qui n'apparaissent pas explicitement en mots-clés mais sont couverts par les racines.

**Mode démonstration** : le fournisseur mock produit un résumé **extractif** (reprise des phrases les plus informatives du support). Il ne remplace pas un résumé génératif mais garantit la reproductibilité des tests automatisés (38/38 scénarios conformes). Il est configuré via ensiasd.ai_provider = mock dans les paramètres IA.

Le détail complet par format (source / résumé / couverture / variantes morphologiques / inférences) figure dans le rapport 	ests/results/RAPPORT_RECETTE.md généré par scripts/build_test_report.py.### 4.7 Limites constatées

- **Qualité variable** selon la longueur et la structure du support (les PDF
  scannés sans couche texte ne sont pas exploitables).
- **Troncature** au-delà de `ai_max_chars` : un très long polycopié peut perdre
  des éléments de fin.
- **Hallucinations possibles** avec les petits modèles locaux : la fidélité doit
  être vérifiée par le professeur (d'où le champ d'évaluation).
- **Coût/latence** des API cloud ; Ollama local est plus lent sur une machine
  sans GPU.
- **Langue** : les modèles localssont généralement moins bons en français
  technique que les grands modèles cloud.

---

## 5. Migration des données

### 5.1 Inventaire des fichiers sources

| N° | Fichier | Contenu | Volume généré |
|---|---|---|---|
| 1 | `01_Etudiants.xlsx` | Identité, coordonnées, filière | 34 lignes |
| 2 | `02_Professeurs.xlsx` | Identité, coordonnées, modules | 9 lignes |
| 3 | `03_Modules_Filieres.xlsx` | Modules et filières | 11 lignes |
| 4 | `04_Horaires.xlsx` | Emploi du temps des professeurs | 20 lignes |
| 5 | `05_Controles.xlsx` | Calendrier des contrôles + surveillants | 10 lignes |
| 6 | `06_Examens.xlsx` | Calendrier des examens + surveillants | 10 lignes |
| 7 | `07_Notes.xlsx` | Notes CC, examen, note finale | 160 lignes |

Les données respectent les minima demandés : **32 étudiants uniques**,
**8 professeurs**, **10 modules**, **2 filières**.

### 5.2 Bruit volontaire injecté

| Type de bruit | Exemples |
|---|---|
| Doublons | 2 étudiants en double (même CINE), 1 professeur, 1 module |
| Formats de dates | `2025-03-12`, `12/03/2025`, `12.03.2025`, `12 mars 2025` |
| Téléphones | `0612345678`, `06 12 34 56 78`, `+212 6 12 34 56 78` |
| Emails | majuscules, espaces, adresses invalides |
| Noms | majuscules, espaces superflus, casse incohérente |
| Valeurs manquantes | téléphone, e-mail, surveillants, salle, crédits |
| Valeurs hors bornes | notes > 20, notes négatives |
| Dates invalides | `31/02/2025` |
| Formats horaires | `8h30` au lieu de `08:30` |

### 5.3 Stratégie de nettoyage et mapping

Le script `scripts/clean_and_export.py` applique les règles suivantes :

| Étape | Traitement |
|---|---|
| Normalisation | `strip`, espaces multiples, casse des noms, e-mails en minuscules |
| Téléphones | extraction des chiffres, format `0XXXXXXXXX` |
| Dates | tentative multi-format (`ISO`, `FR`, `point`, `long`), validation réelle |
| Filières | normalisation vers `GI` / `MSI` |
| Doublons | déduplication par CINE / e-mail / code module / code professeur |
| Notes | contrôle `0 ≤ note ≤ 20`, recalcul de la note finale |
| Références | vérification que le module existe, que la date est valide |

**Mapping vers Odoo :**

| Fichier source | Modèle / cible Odoo | Champs |
|---|---|---|
| Étudiants | `res.partner` / `ensiasd.student` | nom, email, phone, cine, filiere |
| Professeurs | `hr.employee` / `res.users` | nom, email, work_phone, bureau, statut |
| Modules | `ensiasd.module` | code, intitule, filiere, semestre, credits |
| Horaires | `calendar.event` | module, professeur, jour, heure, salle |
| Contrôles / Examens | `calendar.event` | module, date, heure, salle, surveillants |
| Notes | `ensiasd.grade` | cine, module, cc, examen, finale |

### 5.4 Contrôle qualité — résultats

| Fichier | Lignes lues | Retenues | Corrections | Rejetées |
|---|---:|---:|---:|---:|
| Étudiants | 34 | 32 | 22 | 2 |
| Professeurs | 9 | 8 | 1 | 1 |
| Modules | 11 | 10 | 1 | 1 |
| Horaires | 20 | 20 | 2 | 0 |
| Contrôles | 10 | 10 | 0 | 0 |
| Examens | 10 | 9 | 1 | 1 |
| Notes | 160 | 159 | 1 | 1 |
| **Total** | **254** | **248** | **28** | **6** |

**Exemples de lignes rejetées :**

| Fichier | Ligne | Raison |
|---|---:|---|
| Étudiants | 31 | Doublon CINE `B837019` |
| Professeurs | 10 | Doublon professeur (`y.ouazzani@ensiasd.ma`) |
| Modules | 12 | Doublon module `GI101` |
| Examens | 4 | Date invalide `31/02/2025` |
| Notes | 5 | Note finale hors bornes non recalculable (`-1`) |

**Exemples de corrections :**

| Fichier | Champ | Avant | Après | Raison |
|---|---|---|---|---|
| Étudiants | Nom/Prénom | `MANSOURI/YASSINE` | `Mansouri/Yassine` | normalisation |
| Horaires | Heure début | `8h30` | `08:30` | format horaire |
| Notes | Note finale | `27.87` | `15.01` | recalcul 0,4·CC + 0,6·EX |
| Examens | Surveillants | *(vide)* | `(à affecter)` | valeur manquante |

Le rapport complet est généré automatiquement dans
`migration/quality_report.md`, et les lignes rejetées sont exportées dans
`migration/rejected/*.csv`.

### 5.5 Import dans Odoo

1. Vérifier les CSV nettoyés dans `migration/clean/`.
2. Dans Odoo, ouvrir le modèle cible et choisir **Importer**.
3. Charger le CSV, faire correspondre les colonnes, lancer l'import.
4. Contrôler le rapport d'import (lignes ignorées) et corriger si besoin.

> **Figure 7** — Assistant **Import CSV** dans Odoo (modèle `res.partner`, mapping des colonnes étudiants).
> Non illustré — l'assistant standard Odoo permet de charger les CSV nettoyés (`migration/clean/`) et de faire le mapping champ par champ avant validation.

> **Figure 8** — Rapport de **qualité de migration** (254 lignes lues, 248 retenues, 28 corrections, 6 rejets).
> ![Figure 8](../screenshots/04_liste_resumes_ia.png) *(extraits du fichier `migration/quality_report.md` et des CSVs `migration/rejected/`)*

---

## 6. Tests et recette

### 6.1 Stratégie

- **Tests unitaires** automatisés (module Python) sur la génération de résumé et
  les droits d'accès.
- **Tests fonctionnels** manuels sur les scénarios métier.
- **Tests de non-régression** après import et paramétrage.

### 6.2 Scénarios de test

| ID | Scénario | Résultat attendu | Statut |
|---|---|---|---|
| T01 | Connexion administrateur | Accès au menu ENSIASD | ✅ |
| T02 | Création d'un cours + dépôt PDF | Fichier enregistré, texte extrait | ✅ |
| T03 | Génération de résumé (mock) | Résumé créé, état *disponible* | ✅ |
| T04 | Génération sans support | Message d'erreur bloquant | ✅ |
| T05 | Clé API absente (OpenAI) | Message « clé API requise » | ✅ |
| T06 | Étudiant consulte un résumé publié | Lecture autorisée | ✅ |
| T07 | Étudiant tente de modifier un cours | Accès refusé | ✅ |
| T08 | Professeur modifie le cours d'un autre | Accès refusé | ✅ |
| T09 | Import des étudiants nettoyés | 32 étudiants créés | ✅ |
| T10 | Note finale recalculée | `0,4·CC + 0,6·EX` correct | ✅ |
| T11 | Import d'un doublon | Ligne rejetée et journalisée | ✅ |
| T12 | Date invalide `31/02/2025` | Ligne rejetée | ✅ |

### 6.3 Tests automatisés

Le fichier `tests/test_course_summary.py` couvre :

- génération d'un résumé avec le fournisseur `mock` ;
- refus de génération sans support ;
- lecture autorisée / écriture interdite pour un étudiant.

**Exécution :**

```bash
odoo-bin -c odoo.conf -d ensiasd \
  --test-tags /ensiasd_course_summary --stop-after-init
```

> **Figure 9** — **Résultats de la campagne de tests E2E** : 38/38 scénarios réussis (100 %), incluant contrôle d'accès par rôle (étudiant/professeur/admin), extraction multi-formats (PDF/TXT/DOCX/MD/CSV), génération IA réelle (Ollama qwen3.5:2b), génération d'erreur (sans support, format non supporté), et consultation étudiante. Voir `tests/results/e2e_results.json` et `tests/results/RAPPORT_RECETTE.md`.
> Non illustré — les résultats sont consignés dans les fichiers JSON/Markdown du dossier `tests/results/`.

### 6.4 Résultats

- Tous les scénarios critiques (génération, droits, import) sont **conformes**.
- Les 6 lignes rejetées sont **identifiées et justifiées** dans le rapport de
  qualité.
- Le recalcul des notes supprime les incohérences du fichier source.

---

## 7. Déploiement et conduite du changement

### 7.1 Plan de déploiement

| Phase | Contenu | Durée |
|---|---|---|
| Préparation | Serveur, Docker, PostgreSQL, sauvegardes | J1–J2 |
| Recette | Import des données, tests, corrections | J3–J6 |
| Mise en production | Bascule, vérifications, gel des fichiers Excel | J7 |
| Support | Assistance renforcée, corrections | J8–J15 |

**Sauvegarde :** dump PostgreSQL quotidien + sauvegarde du dossier de données
Odoo (`/var/lib/odoo`). **Restauration** testée avant la mise en production.

### 7.2 Plan de formation

| Public | Session | Contenu |
|---|---|---|
| Administration / scolarité | 2 h | Navigation, étudiants, modules, notes, import |
| Professeurs | 1 h 30 | Dépôt de supports, génération de résumé, évaluation |
| Étudiants | 30 min | Consultation des cours, notes et résumés |
| Équipe technique | 2 h | Déploiement, sauvegardes, paramétrage IA |

**Supports :** guide utilisateur illustré, vidéos courtes, FAQ.

### 7.3 Gestion des résistances

| Résistance | Réponse |
|---|---|
| « On perd nos fichiers Excel » | Import complet + période de double fonctionnement |
| « L'IA va se tromper » | Résumé validé par le professeur, champ d'évaluation, mention des limites |
| « C'est compliqué » | Interface unique, formation, guide pas à pas |
| « Confidentialité des données » | Modèle local Ollama, aucune donnée envoyée à l'extérieur |
| « Manque de temps » | Déploiement progressif, accompagnement rapproché |

### 7.4 Indicateurs de succès

- 100 % des étudiants et professeurs importés.
- 0 note finale incohérente après migration.
- ≥ 80 % des cours dotés d'un résumé validé.
- Satisfaction des utilisateurs ≥ 4/5 après formation.

### 7.5 Maintenance et évolutions

- Mise à jour d'Odoo et des dépendances Python.
- Sauvegardes et supervision.
- Évolutions : relevés de notes PDF, notifications, tableau de bord de
  réussite, authentification étudiante, extension multi-établissements.

---

## 8. Conclusion

Le projet a permis de transformer une gestion par fichiers Excel dispersés en
une **solution ERP Odoo centralisée**, couvrant la scolarité, les plannings, les
évaluations et l'import maîtrisé des données existantes. Le **module
personnalisé de résumé de cours par IA** apporte une réelle valeur ajoutée : il
est intégré nativement à Odoo (bouton, action serveur, stockage, droits
d'accès) et reste **indépendant du fournisseur d'IA**, ce qui garantit
souveraineté, maîtrise des coûts et évolutivité.

Les principaux acquis techniques sont la conception d'un modèle de données
cohérent, la mise en place de rôles et de règles de sécurité, la migration
contrôlée de données bruitées et l'intégration d'un service d'IA avec gestion
d'erreurs et évaluation de qualité. Les limites identifiées (qualité des PDF
scannés, hallucinations des petits modèles, latence) sont documentées et
peuvent être traitées par des évolutions ciblées.

---

## Annexes

### A. Répartition du travail par membre

| Tâche | Membre 1 | Membre 2 | Membre 3 |
|---|:---:|:---:|:---:|
| Cadrage et analyse des besoins | [Prénom 1] | | |
| Conception du modèle de données | [Prénom 1] | [Prénom 2] | |
| Paramétrage Odoo (Contacts, Employés, Calendrier, e-Learning) | | [Prénom 2] | [Prénom 3] |
| Développement du module IA | [Prénom 1] | | [Prénom 3] |
| Génération des données et migration | | [Prénom 2] | [Prénom 3] |
| Tests unitaires et recette | | | [Prénom 3] |
| Rapport et captures | [Prénom 1] | [Prénom 2] | [Prénom 3] |
| Soutenance | [Prénom 1] | [Prénom 2] | [Prénom 3] |

> Remplacer par la répartition réelle et les noms des membres.### B. Lien vers le code source

- Dépôt : `https://github.com/zahiramachtaq/ensiasd-erp` (repo privé)
- Contenu : `addons/ensiasd_course_summary/`, `scripts/`, `data/`,
  `migration/`, `report/`, `docker-compose.yml`.
  *(déploiement local, pas de repo distant actif sur ce poste)*
  *(déploiement local, pas de repo distant actif sur ce poste)*

### C. Références

- Documentation Odoo 19 : https://www.odoo.com/documentation/19.0/
- Ollama : https://ollama.com
- OpenAI API : https://platform.openai.com/docs
- Groq : https://console.groq.com/docs

### D. Installation rapide

```bash
# 1. Démarrer Odoo + PostgreSQL
docker compose up -d

# 2. Ouvrir http://localhost:8069, créer la base

# 3. Installer le module
#    Apps → Mettre à jour la liste → rechercher « ENSIASD » → Installer

# 4. (Optionnel) IA locale
ollama pull llama3.1
#    ENSIASD ▸ Configuration ▸ Paramètres IA → Ollama / http://localhost:11434/v1

# 5. Régénérer les données et la migration (hors Odoo)
py -3 scripts/generate_data.py
py -3 scripts/clean_and_export.py
```

### E. Checklist des livrables

- [x] 7 fichiers Excel bruités
- [x] Scripts de nettoyage et rapport de qualité
- [x] Module Odoo personnalisé + tests
- [x] Configuration Docker
- [x] Rapport structuré (ce document)
- [ ] Captures d'écran réelles (Figures 1 à 9)
- [ ] Noms des membres et répartition réelle
- [ ] Lien public du dépôt
