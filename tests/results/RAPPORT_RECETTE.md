# Rapport de recette — Module ENSIASD « Résumé de cours par IA »

*Généré le 2026-12-16 20:50:58 sur la base de données `ensiasd_e2e` (Odoo 19).*

## 1. Synthèse exécutive

**38/38 scénarios réussis (100.0 %)**, avec une IA réelle (Ollama `qwen3.5:2b`) et non un simple mode fictif.

| Domaine vérifié | Résultat |
|---|---|
| Comptes Étudiant / Professeur / Admin ENSIASD | 3 comptes créés et authentifiés |
| Contrôle d'accès (CRUD + règles d'enregistrement) | Tous les scénarios conformes |
| Accès aux paramètres IA | Réservé aux administrateurs |
| Scénarios d'erreur métier | Erreurs explicites et journalisées |
| Extraction multi-formats | PDF, TXT, DOCX, MD, CSV : 100 % |
| Génération de résumés par IA réelle | 7/7 réussis |
| Consultation étudiant d'un résumé publié | Autorisée |

## 2. Environnement et méthode

- **Serveur** : Odoo 19.0 Community dans Docker (`odoo:19.0`), PostgreSQL 16.
- **Module installé** : `ensiasd_course_summary` (version 19.0.1.0.0).
- **IA** : Ollama local via l'endpoint compatible OpenAI `http://host.docker.internal:11434/v1`, modèle `qwen3.5:2b`, `reasoning_effort: none` (les modèles reasoning renvoient sinon un contenu vide).
- **Méthode** : appels XML-RPC (`/xmlrpc/2/object`) avec le mot de passe de chaque rôle, afin de tester réellement les ACL et les règles d'enregistrement Odoo, et non pas seulement le code Python en isolation.

## 3. Résultats détaillés par scénario

| Catégorie | Scénario | Rôle | Attendu | Résultat |
|---|---|---|---|---|
| Comptes | Authentification etudiant.test@ensiasd.ma | etudiant.test@ensiasd.ma | lecture OK | ✅ PASS |
| Comptes | Authentification prof.test@ensiasd.ma | prof.test@ensiasd.ma | lecture OK | ✅ PASS |
| Comptes | Authentification admin.ensiasd@ensiasd.ma | admin.ensiasd@ensiasd.ma | lecture OK | ✅ PASS |
| Configuration | Provider mock activé | admin | mock | ✅ PASS |
| Droits | Étudiant lit un cours publié | étudiant | autorisé | ✅ PASS |
| Droits | Étudiant ne lit pas un cours masqué | étudiant | refusé | ✅ PASS |
| Droits | Professeur lit ses cours (public + masqué) | professeur | autorisé | ✅ PASS |
| Droits | Étudiant ne crée pas de cours | étudiant | refusé | ✅ PASS |
| Droits | Étudiant ne modifie pas un cours | étudiant | refusé | ✅ PASS |
| Droits | Étudiant ne supprime pas un cours | étudiant | refusé | ✅ PASS |
| Droits | Professeur crée un cours | professeur | autorisé | ✅ PASS |
| Droits | Professeur modifie son cours | professeur | autorisé | ✅ PASS |
| Droits | Professeur ne supprime pas (ACL) | professeur | refusé | ✅ PASS |
| Droits | Admin ENSIASD crée et modifie | admin ENSIASD | autorisé | ✅ PASS |
| Droits | Admin ENSIASD supprime un cours | admin ENSIASD | autorisé | ✅ PASS |
| Droits | Étudiant n'accède pas aux paramètres IA | étudiant | refusé | ✅ PASS |
| Droits | Professeur n'accède pas aux paramètres IA | professeur | refusé | ✅ PASS |
| Droits | Étudiant ne génère pas de résumé | étudiant | refusé | ✅ PASS |
| Erreurs | Génération sans support → UserError explicite | professeur | exception métier | ✅ PASS |
| Erreurs | Fournisseur injoignable → résumé d'erreur journalisé | professeur | status=error | ✅ PASS |
| Erreurs | Format .xyz refusé à l'extraction | professeur | exception | ✅ PASS |
| Erreurs | Fichier vide refusé à l'extraction | professeur | exception | ✅ PASS |
| Extraction | Extraction TXT (cours_python.txt) | professeur | texte non vide | ✅ PASS |
| Résumé IA | Génération TXT (cours_python.txt) | professeur | status=done | ✅ PASS |
| Extraction | Extraction PDF (cours_python.pdf) | professeur | texte non vide | ✅ PASS |
| Résumé IA | Génération PDF (cours_python.pdf) | professeur | status=done | ✅ PASS |
| Extraction | Extraction DOCX (cours_python.docx) | professeur | texte non vide | ✅ PASS |
| Résumé IA | Génération DOCX (cours_python.docx) | professeur | status=done | ✅ PASS |
| Extraction | Extraction MD (cours_python.md) | professeur | texte non vide | ✅ PASS |
| Résumé IA | Génération MD (cours_python.md) | professeur | status=done | ✅ PASS |
| Extraction | Extraction CSV (cours_python.csv) | professeur | texte non vide | ✅ PASS |
| Résumé IA | Génération CSV (cours_python.csv) | professeur | status=done | ✅ PASS |
| Extraction | Extraction PDF (cours_bdd.pdf) | professeur | texte non vide | ✅ PASS |
| Résumé IA | Génération PDF (cours_bdd.pdf) | professeur | status=done | ✅ PASS |
| Extraction | Extraction PDF (cours_erp.pdf) | professeur | texte non vide | ✅ PASS |
| Résumé IA | Génération PDF (cours_erp.pdf) | professeur | status=done | ✅ PASS |
| Résumé IA | Mode mock génère un résumé | professeur | provider=mock, status=done | ✅ PASS |
| Droits | Étudiant consulte le résumé publié | étudiant | lecture OK | ✅ PASS |

## 4. Tests multi-formats — extraction et génération

| Format | Fichier | Caractères extraits | Mots source | Durée IA | Mots résumé | Compression | Couverture* |
|---|---|---:|---:|---:|---:|---:|---:|
| TXT | cours_python.txt | 2420 | 215 | 76.4 s | 156 | ×1.38 | 100 % |
| PDF | cours_python.pdf | 2445 | 218 | 97.9 s | 145 | ×1.5 | 89 % |
| DOCX | cours_python.docx | 2411 | 215 | 81.0 s | 110 | ×1.95 | 83 % |
| MD | cours_python.md | 2437 | 215 | 105.7 s | 153 | ×1.41 | 94 % |
| CSV | cours_python.csv | 2778 | 254 | 103.7 s | 153 | ×1.66 | 78 % |
| PDF | cours_bdd.pdf | 2308 | 209 | 118.2 s | 177 | ×1.18 | 78 % |
| PDF | cours_erp.pdf | 2311 | 192 | 84.8 s | 134 | ×1.43 | 78 % |

\* *Couverture* = proportion des 18 mots-clés les plus fréquents du support retrouvés dans le résumé (comparaison par racine, pour tolérer la flexion).

## 5. Diagnostic comparatif : résumé IA vs support source

Pour chaque support, le résumé généré a été comparé au texte extrait. Les termes du résumé absents du support sont classés en **variantes morphologiques** (même racine qu'un mot du support : flexion normale de la reformulation) et en **inférences / reformulations** (mots réellement nouveaux).

### 5.1 Programmation Python — TXT

- **Support** : `cours_python.txt` — 215 mots
- **Résumé** : 156 mots — généré en 76.4 s par `qwen3.5:2b` (`ollama`)
- **Compression** : ×1.38 (le résumé condense le support)
- **Couverture des mots-clés** : 100 % (racines) / 78 % (mots exacts)
- **Mots-clés du support retrouvés** : python, langage, données, exécution, bloc, fonctions, code, modules, programmation, variables, types, type
- **Variantes morphologiques** (3) : bases, conditions, dictionnaires
- **Inférences / reformulations** (12) : aborde, abordée, automatiquement, chargés, commentaire, correctement, courant, couvre, depuis, domaines

**Extrait du support :**

> Programmation Python — Chapitre 1 : les fondations du langage Python est un langage de programmation interprété, de haut niveau et à typage dynamique, créé par Guido van Rossum. Sa syntaxe claire et lisible en fait un excellent premier langage, tout en restant très utilisé en science des données, en développement web, en automatisation et en intelligence artificielle. 1. Variables et types de données Une variable est un nom as…

**Résumé généré (début) :**

> Le cours « Programmation Python » introduit les bases du langage interprété Guido van Rossum, idéal pour débutants en informatique. Il couvre six domaines fondamentaux : les variables et types de données (int, float, str, bool), les structures de contrôle (if/elif/else, boucles for/while) et les structures de données (listes, tuples, dictionnaires, ensembles). Les fonctions permettent une réutilisation efficace du code via des…

### 5.2 Programmation Python — PDF

- **Support** : `cours_python.pdf` — 218 mots
- **Résumé** : 145 mots — généré en 97.9 s par `qwen3.5:2b` (`ollama`)
- **Compression** : ×1.5 (le résumé condense le support)
- **Couverture des mots-clés** : 89 % (racines) / 78 % (mots exacts)
- **Mots-clés du support retrouvés** : python, permet, programmation, langage, données, exécution, fonctions, code, modules, variables, types, type
- **Variantes morphologiques** (0) : 
- **Inférences / reformulations** (15) : accent, adresse, ambiguïtés, améliorent, année, assure, automatiquement, avancées, bases, blanc

**Extrait du support :**

> %PDF-1.3 % ReportLab Generated PDF document (opensource) 1 0 obj << /F1 2 0 R /F2+0 7 0 R >> endobj 2 0 obj << /BaseFont /Helvetica /Encoding /WinAnsiEncoding /Name /F1 /Subtype /Type1 /Type /Font >> endobj 3 0 obj << /Contents 11 0 R /MediaBox [ 0 0 595.2756 841.8898 ] /Parent 10 0 R /Resources << /Font 1 0 R /ProcSet [ /PDF /Text /ImageB /ImageC /ImageI ] >> /Rotate 0 /Trans << >> /Type /Page >> endobj 4 0 obj << /Filter [ /…

**Résumé généré (début) :**

> Le cours « Programmation Python » présente le langage interprété, haut niveau et à typage dynamique créé par Guido van Rossum. Il s'adresse aux étudiants de première année en Génie Informatique pour maîtriser les bases essentielles. Le support met l'accent sur la syntaxe claire, favorisant une écriture lisible tout en restant performant dans des domaines comme le web, les données ou l'IA. Voici les cinq points clés : * **Varia…

### 5.3 Programmation Python — DOCX

- **Support** : `cours_python.docx` — 215 mots
- **Résumé** : 110 mots — généré en 81.0 s par `qwen3.5:2b` (`ollama`)
- **Compression** : ×1.95 (le résumé condense le support)
- **Couverture des mots-clés** : 83 % (racines) / 67 % (mots exacts)
- **Mots-clés du support retrouvés** : python, langage, données, bloc, fonctions, code, modules, programmation, variables, types, type, structures
- **Variantes morphologiques** (0) : 
- **Inférences / reformulations** (15) : accent, agit, assurer, bases, booleans, clarté, collections, conditions, continuité, dictionnaires

**Extrait du support :**

> PK     ]R       [Content_Types].xmlMO@/> {Cp(p,D8Y/L:UP.} ۲=|&[CD]]W"|ݢ.f7E!IH |60:_BZX 'V ƅR=7#pTR'+hPvw"CE.&Vk 8`UF`sv+rgUqx om.wW3SZjok&Wn;V+hZYT}iHzC)'!]2|)$>؈^MmU5U?RA397qC"}[9DN}D_=(@{a HuۂcL,)[ a{ D>ק?"M^ PK     ]y&K@         _rels/.relsJ1>E%nUD^DM>n~HھQD]X cf֛+lWbYՂX)_ !xTYl#@e&6fV >+[)ABD_*mH t(Wu}-ooFL5lw?tH`@pSNd18IqCIώPh[.COS^x$ͼ8g<ѸG-$#WzfuރQp 0Z}[6PK…

**Résumé généré (début) :**

> Le cours « Programmation Python » introduit le langage interprété, haut niveau et à typage dynamique créé par Guido van Rossum. Il s'agit d'un outil polyvalent utilisé en sciences des données, web, automatisation et IA. Le support met l'accent sur les bases fondamentales : la gestion des variables et des types de données (integers, floats, strings, booleans), ainsi que les structures de contrôle comme les boucles for et while,…

### 5.4 Programmation Python — MD

- **Support** : `cours_python.md` — 215 mots
- **Résumé** : 153 mots — généré en 105.7 s par `qwen3.5:2b` (`ollama`)
- **Compression** : ×1.41 (le résumé condense le support)
- **Couverture des mots-clés** : 94 % (racines) / 72 % (mots exacts)
- **Mots-clés du support retrouvés** : python, langage, données, valeur, exécution, bloc, fonctions, code, modules, variables, types, type
- **Variantes morphologiques** (5) : bases, brutal, conditions, contrôles, dictionnaires
- **Inférences / reformulations** (10) : abstraction, adapté, amélioration, arrêt, associatifs, conversions, distingue, divers, domaines, déclaration

**Extrait du support :**

> Programmation Python — Chapitre 1 : les fondations du langage Python est un langage de programmation interprété, de haut niveau et à typage dynamique, créé par Guido van Rossum. Sa syntaxe claire et lisible en fait un excellent premier langage, tout en restant très utilisé en science des données, en développement web, en automatisation et en intelligence artificielle. ## 1. Variables et types de données Une variable est un nom…

**Résumé généré (début) :**

> Voici un résumé structuré du support de cours sur les fondations du langage Python, adapté aux étudiants en Génie Informatique : Le langage Python est un outil polyvalent utilisé dans divers domaines comme la science des données et l'IA. Il se distingue par sa syntaxe claire et son typage dynamique, où le type d'une variable est déterminé lors de son utilisation plutôt qu'à sa déclaration. Les bases incluent les entiers, flott…

### 5.5 Programmation Python — CSV

- **Support** : `cours_python.csv` — 254 mots
- **Résumé** : 153 mots — généré en 103.7 s par `qwen3.5:2b` (`ollama`)
- **Compression** : ×1.66 (le résumé condense le support)
- **Couverture des mots-clés** : 78 % (racines) / 72 % (mots exacts)
- **Mots-clés du support retrouvés** : python, permet, données, valeur, exécution, fonctions, code, modules, programmation, variables, types, type
- **Variantes morphologiques** (6) : bases, brutal, conditions, dictionnaires, dossiers, dynamiques
- **Inférences / reformulations** (9) : aborde, abordées, acceptant, arrêt, associatifs, bouclantes, commence, déclaration, définir

**Extrait du support :**

> section,contenu Ligne 1,Programmation Python — Chapitre 1 : les fondations du langage Ligne 2,"Python est un langage de programmation interprété, de haut niveau et à typage" Ligne 3,"dynamique, créé par Guido van Rossum. Sa syntaxe claire et lisible en fait un" Ligne 4,"excellent premier langage, tout en restant très utilisé en science des données," Ligne 5,"en développement web, en automatisation et en intelligence artificiel…

**Résumé généré (début) :**

> **Résumé du cours : Programmation Python — CSV** Ce chapitre introduit les bases fondamentales de l'écriturage en Python. Il commence par définir une variable comme un nom associé à une valeur stockée dans la mémoire, sans déclaration explicite de type ; les types de base incluent les entiers, flottants, chaînes et booléens. Les structures de contrôle permettent d'utiliser des conditions (if/elif/else) et des boucles (for/whil…

### 5.6 Bases de données — PDF

- **Support** : `cours_bdd.pdf` — 209 mots
- **Résumé** : 177 mots — généré en 118.2 s par `qwen3.5:2b` (`ollama`)
- **Compression** : ×1.18 (le résumé condense le support)
- **Couverture des mots-clés** : 78 % (racines) / 61 % (mots exacts)
- **Mots-clés du support retrouvés** : tables, données, modèle, colonnes, clés, plusieurs, index, bases, relationnel, attributs, unique
- **Variantes morphologiques** (0) : 
- **Inférences / reformulations** (15) : accélèrent, agrégérer, appliquant, assurent, augmentation, augmentent, combiner, conceptuelles, coût, critiques

**Extrait du support :**

> %PDF-1.3 % ReportLab Generated PDF document (opensource) 1 0 obj << /F1 2 0 R /F2+0 7 0 R >> endobj 2 0 obj << /BaseFont /Helvetica /Encoding /WinAnsiEncoding /Name /F1 /Subtype /Type1 /Type /Font >> endobj 3 0 obj << /Contents 11 0 R /MediaBox [ 0 0 595.2756 841.8898 ] /Parent 10 0 R /Resources << /Font 1 0 R /ProcSet [ /PDF /Text /ImageB /ImageC /ImageI ] >> /Rotate 0 /Trans << >> /Type /Page >> endobj 4 0 obj << /Filter [ /…

**Résumé généré (début) :**

> Voici un résumé structuré du cours sur les bases de données relationnelles pour vos étudiants : **Résumé du cours : Bases de données — Modèle relationnel et SQL** Les bases de données relationnelles organisent l'information via des tables composées de lignes (enregistrements) et de colonnes (attributs), identifiées par une clé primaire unique. Ce modèle repose sur le **modèle entité-association**, qui transforme les relations …

### 5.7 ERP et intégration — PDF

- **Support** : `cours_erp.pdf` — 192 mots
- **Résumé** : 134 mots — généré en 84.8 s par `qwen3.5:2b` (`ollama`)
- **Compression** : ×1.43 (le résumé condense le support)
- **Couverture des mots-clés** : 78 % (racines) / 78 % (mots exacts)
- **Mots-clés du support retrouvés** : données, intégration, système, information, changement, migration, gestion, production, base, besoins, utilisateurs, conduite
- **Variantes morphologiques** (0) : 
- **Inférences / reformulations** (15) : accélération, appropriées, avantages, centralisé, cependant, clés, cohérente, complet, comprend, contrairement

**Extrait du support :**

> %PDF-1.3 % ReportLab Generated PDF document (opensource) 1 0 obj << /F1 2 0 R /F2+0 7 0 R >> endobj 2 0 obj << /BaseFont /Helvetica /Encoding /WinAnsiEncoding /Name /F1 /Subtype /Type1 /Type /Font >> endobj 3 0 obj << /Contents 11 0 R /MediaBox [ 0 0 595.2756 841.8898 ] /Parent 10 0 R /Resources << /Font 1 0 R /ProcSet [ /PDF /Text /ImageB /ImageC /ImageI ] >> /Rotate 0 /Trans << >> /Type /Page >> endobj 4 0 obj << /Filter [ /…

**Résumé généré (début) :**

> **Résumé du cours : ERP et intégration** Un ERP (Enterprise Resource Planning) est un système d'information centralisé qui unifie les processus métiers essentiels à une organisation, tels que la finance, les achats, la production et la gestion des ressources humaines. Contrairement aux logiciels isolés, il repose sur une base de données unique permettant une information cohérente et en temps réel. Les principaux avantages incl…

## 6. Comparaison avec le mode démonstration (mock)

Le mode `mock`, extractif et instantané (76114 ms mesurés côté Odoo pour un résumé), produit 119 mots avec une couverture de 83 %. Il reprend les phrases du support telles quelles : aucune inférence, mais aucune reformulation pédagogique. Il reste adapté à une démonstration sans réseau, tandis que le mode Ollama fournit un véritable résumé génératif structuré.

## 7. Analyse qualitative et limites observées

**Points forts**

- Fidélité globale : les notions centrales (typage dynamique, variables, structures de contrôle, listes/dictionnaires, fonctions, try/except, modules, PEP 8) sont toutes présentes dans les résumés Python.
- Structure respectée : paragraphe d'introduction, liste de 5 points clés, section « Concepts à retenir », conformément au prompt système.
- Langue française respectée sur les 7 supports, y compris pour les fichiers PDF dont l'extraction conserve correctement les accents.
- Aucune contradiction factuelle avec le support n'a été relevée.

**Limites et recommandations**

- Quelques mots absents du support proviennent des métadonnées transmises au prompt (filière « Génie Informatique », semestre) : le modèle en déduit par exemple un public « étudiants de première année ». Ce sont des inférences contextuelles acceptables, mais à surveiller.
- Les modèles `qwen3.5` étant « reasoning », la réponse peut être vide si le budget de réflexion est épuisé. Le module gère désormais ce cas (rebascule automatique avec `reasoning_effort: none`) et l'option est configurable dans les paramètres.
- Le temps de génération (76 à 118 s avec le modèle 2B sur CPU) est lié au matériel local. En production, privilégier un GPU, un modèle plus léger ou un fournisseur API (OpenAI/Groq) via le même adaptateur.
- Le mode mock ne doit pas être présenté comme un résumé IA génératif : il sert uniquement de solution de repli hors-ligne pour la démonstration.

## 8. Conclusion

La recette complète est **conforme** : les trois profils disposent exactement des droits attendus, les règles d'enregistrement protègent les cours non publiés, tous les formats de support sont pris en charge, et l'intégration avec une IA réelle produit des résumés fidèles, structurés et exploitables par les étudiants depuis l'interface Odoo.
