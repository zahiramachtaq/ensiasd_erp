{
    "name": "ENSIASD - Résumé de cours par IA",
    "summary": "Module personnalisé : dépôt de supports de cours et génération de résumés par IA",
    "description": """
Module métier personnalisé pour l'ENSIASD Taroudant.

Il ajoute à Odoo une fonctionnalité absente du standard : le professeur dépose
le support d'un cours, déclenche la génération d'un résumé par un modèle d'IA
(OpenAI, Groq, Ollama en local, ou mode démonstration), et l'étudiant consulte
le résumé enregistré directement dans Odoo.
""",
    "version": "19.0.1.0.0",
    "category": "Education",
    "author": "Trinôme ERP - ENSIASD",
    "website": "https://www.ensiasd.ma",
    "license": "LGPL-3",
    "depends": ["base", "mail"],
    "data": [
        "security/security.xml",
        "security/ir.model.access.csv",
        "views/ensiasd_course_views.xml",
        "views/ensiasd_course_summary_views.xml",
        "views/res_config_settings_views.xml",
        "views/menus.xml",
    ],
    "installable": True,
    "application": True,
}
