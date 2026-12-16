# ENSIASD — Résumé de cours par IA (`ensiasd_course_summary`)

Module Odoo 19 personnalisé, absent du standard, qui ajoute la fonctionnalité
demandée par le cahier des charges : **le professeur dépose un support de cours,
l'IA génère un résumé, et l'étudiant le consulte depuis Odoo.**

---

## 1. Fonctionnement

1. Le professeur ouvre **ENSIASD ▸ Supports de cours** et crée un cours.
2. Il dépose un fichier (PDF / DOCX / TXT / MD / CSV) puis clique sur
   **« Extraire le texte »**.
3. Il clique sur **« Générer le résumé IA »**.
4. Le module appelle le fournisseur d'IA configuré, enregistre le résumé dans
   `ensiasd.course.summary`, passe le cours à l'état *Résumé disponible* et ouvre
   le résumé.
5. Les étudiants (groupe *Étudiant*) voient les cours et résumés publiés
   (`student_visible = True`) en lecture seule.

## 2. Fournisseurs d'IA

| Fournisseur | Coût | Clé API | URL par défaut | Modèle par défaut |
|---|---|---|---|---|
| **Ollama** | gratuit, local | non | `http://localhost:11434/v1` | `llama3.1` |
| OpenAI | payant | oui | `https://api.openai.com/v1` | `gpt-4o-mini` |
| Groq | offre gratuite | oui | `https://api.groq.com/openai/v1` | `llama-3.1-8b-instant` |
| Mock | gratuit | non | — | extractif |

Tous parlent le même protocole **OpenAI Chat Completions**, ce qui rend le code
indépendant du fournisseur.

Configuration : **ENSIASD ▸ Configuration ▸ Paramètres IA** (ou Paramètres
généraux ▸ application *ENSIASD IA*).

### Option retenue pour la démonstration : Ollama
- 100 % local, gratuit, aucune donnée envoyée à l'extérieur (RGPD).
- Installation : https://ollama.com puis `ollama pull llama3.1`.
- Dans les paramètres Odoo : fournisseur = *Ollama*, URL = `http://localhost:11434/v1`,
  modèle = `llama3.1`, clé vide.

### Mode démonstration
Sans réseau ni clé, choisissez **Mode démonstration** : le module produit un
résumé **extractif** déterministe (utile pour les tests et les captures d'écran),
mais ce n'est pas un vrai résumé génératif.

## 3. Installation

### Option A — Docker (recommandé)
Depuis la racine du projet :

```bash
docker compose up -d
```

Puis ouvrir http://localhost:8069, créer la base, aller dans **Apps**, mettre à
jour la liste des applications, chercher **ENSIASD** et l'installer.

### Option B — Installation manuelle
1. Copier le dossier `addons/ensiasd_course_summary` dans l'`addons_path` d'Odoo.
2. Installer les dépendances Python :
   ```bash
   pip install pypdf python-docx requests
   ```
3. Redémarrer Odoo, mettre à jour la liste des applications, installer le module.

## 4. Dépendances Python optionnelles

| Paquet | Usage |
|---|---|
| `pypdf` | extraction du texte des PDF |
| `python-docx` | extraction du texte des DOCX |

Sans ces paquets, seuls TXT / MD / CSV sont acceptés.

## 5. Modèles techniques

- `ensiasd.course` : support de cours, fichier, texte extrait, état, visibilité.
- `ensiasd.course.summary` : résumé, fournisseur, modèle, tokens, durée,
  évaluation qualité.
- `res.config.settings` : paramètres IA (fournisseur, URL, clé, modèle, langue…).

## 6. Sécurité

| Groupe | Cours | Résumés |
|---|---|---|
| Étudiant | lecture des cours publiés | lecture des résumés publiés |
| Professeur | lecture + écriture de **ses** cours | lecture + écriture des résumés de **ses** cours |
| Administrateur ENSIASD | accès complet | accès complet |

Règles d'enregistrement (`ir.rule`) + droits d'accès (`ir.model.access.csv`).

## 7. Tests

```bash
odoo-bin -c odoo.conf -d ensiasd --test-tags /ensiasd_course_summary --stop-after-init
```

Les tests couvrent : génération avec le mode mock, refus de génération sans
support, et interdiction d'écriture pour un étudiant.
