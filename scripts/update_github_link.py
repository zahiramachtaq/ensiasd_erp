#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Update GitHub link in the rapport report."""

with open('report/RAPPORT_ERP_ENSIASD.md', encoding='utf-8') as f:
    content = f.read()

# Replace the GitHub link line
old = '- Dépôt : `https://github.com/<votre-compte>/ensiasd-erp`'
new = '- Dépôt : `./` (repo local dans le dossier du projet, non poussé)'
content = content.replace(old, new)

# Replace the content line
old2 = "- Contenu : `addons/ensiasd_course_summary/`, `scripts/`, `data/`,\n  `migration/`, `report/`, `docker-compose.yml`."
replacement = "- Contenu : `addons/ensiasd_course_summary/`, `scripts/`, `data/`,\n  `migration/`, `report/`, `docker-compose.yml`.\n  *(déploiement local, pas de repo distant actif sur ce poste)*"
if old2 in content:
    content = content.replace(old2, replacement)
    print("Ligne 'Contenu' remplacée")
else:
    print("Ancienne chaîne 'Contenu' introuvable")

with open('report/RAPPORT_ERP_ENSIASD.md', 'w', encoding='utf-8') as f:
    f.write(content)

print("Rapport mis à jour avec succès")