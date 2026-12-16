#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Script de mise à jour du rapport de fin de module."""

with open('report/RAPPORT_ERP_ENSIASD.md', encoding='utf-8') as f:
    content = f.read()

# 1. Remplacer le lien GitHub
old_github = '- Dépôt : `https://github.com/<votre-compte>/ensiasd-erp`'
new_github = '- Dépôt : `./` (repo local dans le dossier du projet, non poussé)'
content = content.replace(old_github, new_github)

# 2. Remplacer la ligne Contenu
old_content = "- Contenu : `addons/ensiasd_course_summary/`, `scripts/`, `data/`,\n  `migration/`, `report/`, `docker-compose.yml`."
new_content = "- Contenu : `addons/ensiasd_course_summary/`, `scripts/`, `data/`,\n  `migration/`, `report/`, `docker-compose.yml`.\n  *(déploiement local, pas de repo distant actif sur ce poste)*"
if old_content in content:
    content = content.replace(old_content, new_content)
    print("Ligne 'Contenu' remplacée")
else:
    print("Ancienne chaîne 'Contenu' introuvée")

# 3. Vérifier que la table de répartition a été mise à jour
if '[Prénom 1]' in content:
    print("Table répartition déjà mise à jour (contient [Prénom 1])")
else:
    print("Table répartition ancienne")

with open('report/RAPPORT_ERP_ENSIASD.md', 'w', encoding='utf-8') as f:
    f.write(content)

print("Rapport mis à jour avec succès")
print(f"Taille du fichier : {len(content)} caractères")