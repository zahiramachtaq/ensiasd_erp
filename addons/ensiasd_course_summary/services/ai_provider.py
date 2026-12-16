# -*- coding: utf-8 -*-
"""
Service d'abstraction du fournisseur d'IA.

Tous les fournisseurs retenus exposent une API compatible OpenAI
(`POST {base_url}/chat/completions`) :

    - ollama  : modèle local, gratuit, aucune clé (http://localhost:11434/v1)
    - openai  : API OpenAI (clé requise)
    - groq    : API Groq, offre gratuite (clé requise)
    - mock    : mode démonstration hors-ligne, résumé extractif déterministe

Le choix du fournisseur est stocké dans les paramètres système Odoo.
"""

from __future__ import annotations

import json
import re
import time

import requests

# Valeurs par défaut par fournisseur
PROVIDERS = {
    "ollama": {
        "label": "Ollama (local, gratuit)",
        "base_url": "http://localhost:11434/v1",
        "model": "llama3.1",
        "needs_key": False,
    },
    "openai": {
        "label": "OpenAI",
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-4o-mini",
        "needs_key": True,
    },
    "groq": {
        "label": "Groq (offre gratuite)",
        "base_url": "https://api.groq.com/openai/v1",
        "model": "llama-3.1-8b-instant",
        "needs_key": True,
    },
    "mock": {
        "label": "Mode démonstration (hors-ligne)",
        "base_url": "",
        "model": "extractive-v1",
        "needs_key": False,
    },
}

SYSTEM_PROMPT = (
    "Tu es un assistant pédagogique de l'ENSIASD Taroudant. "
    "Tu résumes des supports de cours pour des étudiants de licence. "
    "Tu réponds exclusivement en {language}, de façon claire, structurée et fidèle "
    "au contenu fourni, sans inventer d'information."
)

USER_TEMPLATE = """Résume le support de cours ci-dessous.

Contraintes :
- Un résumé de 150 à 250 mots.
- 5 points clés maximum, sous forme de liste à puces.
- Termine par une section "Concepts à retenir" (3 items).
- Ne recopie pas le texte, reformule.

Titre du cours : {title}
Filière : {filiere} — Semestre : {semester}

--- DÉBUT DU SUPPORT ---
{content}
--- FIN DU SUPPORT ---
"""


class AIError(Exception):
    """Erreur de génération de résumé."""


def _post_chat(base_url, model, api_key, messages, temperature, timeout, extra_body=None):
    url = base_url.rstrip("/") + "/chat/completions"
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = "Bearer " + api_key
    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
    }
    if extra_body:
        payload.update(extra_body)

    def _request(body):
        try:
            response = requests.post(url, headers=headers, json=body, timeout=timeout)
        except requests.exceptions.RequestException as exc:
            raise AIError(f"Impossible de joindre le fournisseur d'IA ({url}) : {exc}") from exc
        if response.status_code >= 400:
            raise AIError(
                f"Le fournisseur d'IA a répondu HTTP {response.status_code} : "
                f"{response.text[:400]}"
            )
        try:
            return response.json()
        except ValueError as exc:
            raise AIError(f"Réponse d'IA illisible : {response.text[:400]}") from exc

    data = _request(payload)
    try:
        message = data["choices"][0]["message"]
        content = (message.get("content") or "").strip()
    except (KeyError, IndexError, TypeError) as exc:
        raise AIError(f"Réponse d'IA illisible : {str(data)[:400]}") from exc

    # Certains modèles « reasoning » (qwen3, deepseek-r1) consomment tout le
    # budget de réflexion et renvoient un contenu vide. On retente alors en
    # désactivant explicitement la réflexion via l'extension standard.
    if not content and message.get("reasoning"):
        retry_body = dict(payload)
        retry_body["reasoning_effort"] = "none"
        data = _request(retry_body)
        try:
            message = data["choices"][0]["message"]
            content = (message.get("content") or "").strip()
        except (KeyError, IndexError, TypeError):
            content = ""

    if not content:
        raise AIError(
            "Le fournisseur d'IA a renvoyé une réponse vide "
            "(modèle reasoning : activez 'reasoning_effort: none')."
        )

    return {
        "text": content,
        "model": data.get("model", model),
        "usage": data.get("usage", {}),
    }


def _mock_summary(content: str, title: str, language: str) -> str:
    """Résumé extractif déterministe (aucun appel réseau) pour la démo."""
    text = re.sub(r"\s+", " ", content or "").strip()
    sentences = re.split(r"(?<=[.!?])\s+", text)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 30]
    intro = " ".join(sentences[:4])[:900] or ("Support de cours « %s »." % title)
    bullets = []
    for s in sentences[4:12]:
        bullets.append("- " + s[:160])
        if len(bullets) == 5:
            break
    if not bullets:
        bullets = ["- Le support ne contient pas assez de texte pour un résumé détaillé."]
    return (
        "### Résumé\n"
        f"{intro}\n\n"
        "### Points clés\n"
        + "\n".join(bullets)
        + "\n\n### Concepts à retenir\n"
        "- (mode démonstration) Configurez un fournisseur d'IA réel pour un résumé génératif.\n"
        "- Le résumé est extractif : il reprend les phrases les plus informatives.\n"
        "- Le résultat est enregistré et consultable par les étudiants.\n"
    )


def summarize(content, title, filiere, semester, language, provider, base_url,
              model, api_key, temperature=0.3, timeout=120, max_chars=12000,
              extra_body=None):
    """Génère un résumé et renvoie un dict {text, model, usage, provider, duration_ms}."""
    started = time.time()
    content = (content or "").strip()
    if not content:
        raise AIError("Le support de cours ne contient aucun texte exploitable.")
    content = content[: (max_chars or 12000)]

    provider = provider or "ollama"
    conf = PROVIDERS.get(provider, PROVIDERS["ollama"])
    base_url = base_url or conf["base_url"]
    model = model or conf["model"]

    if provider == "mock":
        txt = _mock_summary(content, title, language)
        return {
            "text": txt,
            "model": conf["model"],
            "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            "provider": provider,
            "duration_ms": int((time.time() - started) * 1000),
        }

    if conf["needs_key"] and not api_key:
        raise AIError(
            f"Le fournisseur « {conf['label']} » nécessite une clé API. "
            "Renseignez-la dans Paramètres > ENSIASD IA."
        )

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT.format(language=language)},
        {
            "role": "user",
            "content": USER_TEMPLATE.format(
                title=title, filiere=filiere, semester=semester, content=content
            ),
        },
    ]
    result = _post_chat(base_url, model, api_key, messages, temperature, timeout, extra_body)
    result["usage"] = result.get("usage") or {}
    result.update(
        {
            "provider": provider,
            "duration_ms": int((time.time() - started) * 1000),
        }
    )
    return result
