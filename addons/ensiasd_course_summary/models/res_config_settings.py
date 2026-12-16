# -*- coding: utf-8 -*-
from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    ai_provider = fields.Selection(
        [
            ("ollama", "Ollama (local, gratuit)"),
            ("openai", "OpenAI"),
            ("groq", "Groq (offre gratuite)"),
            ("mock", "Mode démonstration (hors-ligne)"),
        ],
        string="Fournisseur d'IA",
        config_parameter="ensiasd.ai_provider",
        default="ollama",
        help="Ollama permet un fonctionnement 100% local et gratuit. "
             "OpenAI/Groq nécessitent une clé API. Le mode démonstration "
             "produit un résumé extractif sans appel réseau.",
    )
    ai_base_url = fields.Char(
        string="URL de base de l'API",
        config_parameter="ensiasd.ai_base_url",
        help="Exemples : http://localhost:11434/v1 (Ollama), "
             "https://api.openai.com/v1, https://api.groq.com/openai/v1",
    )
    ai_api_key = fields.Char(
        string="Clé API",
        config_parameter="ensiasd.ai_api_key",
        help="Requis pour OpenAI et Groq. Laisser vide pour Ollama et le mode démonstration.",
    )
    ai_model = fields.Char(
        string="Modèle",
        config_parameter="ensiasd.ai_model",
        help="Exemples : llama3.1 (Ollama), gpt-4o-mini (OpenAI), "
             "llama-3.1-8b-instant (Groq).",
    )
    ai_language = fields.Char(
        string="Langue des résumés",
        config_parameter="ensiasd.ai_language",
        default="Français",
    )
    ai_max_chars = fields.Integer(
        string="Longueur max. du support (caractères)",
        config_parameter="ensiasd.ai_max_chars",
        default=12000,
    )
    ai_timeout = fields.Integer(
        string="Délai d'attente (secondes)",
        config_parameter="ensiasd.ai_timeout",
        default=120,
    )
    ai_temperature = fields.Float(
        string="Température",
        config_parameter="ensiasd.ai_temperature",
        default=0.3,
    )
    ai_extra_body = fields.Char(
        string="Paramètres avancés (JSON)",
        config_parameter="ensiasd.ai_extra_body",
        help="Champs supplémentaires envoyés à l'API, au format JSON. "
             "Exemple pour les modèles reasoning d'Ollama : {\"reasoning_effort\": \"none\"}",
    )
