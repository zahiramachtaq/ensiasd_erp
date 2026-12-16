# -*- coding: utf-8 -*-
"""Campagne de tests de bout en bout du module ENSIASD sur Odoo 19.

Scénarios couverts :
  * 3 comptes (Étudiant / Professeur / Administrateur ENSIASD) + admin standard
  * contrôle d'accès (lecture, création, écriture, suppression, configuration)
  * règles d'enregistrement (cours publié vs masqué, cours d'un autre prof)
  * extraction de texte : PDF, TXT, DOCX, MD, CSV + cas d'erreur (format inconnu, vide)
  * génération de résumés avec IA RÉELLE (Ollama) et mode démonstration (mock)
  * diagnostic comparatif résumé / support source (couverture, fidélité, compression)

Usage : py -3 scripts/e2e_test_odoo.py
"""
from __future__ import annotations

import base64
import json
import re
import sys
import time
import xmlrpc.client
from collections import Counter
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
SAMPLES = BASE / "samples"
RESULTS = BASE / "tests" / "results"
RESULTS.mkdir(parents=True, exist_ok=True)

DB = "ensiasd_e2e"
URL = "http://localhost:8069"
ADMIN_PWD = "admin"

common = xmlrpc.client.ServerProxy(URL + "/xmlrpc/2/common", allow_none=True)
models = xmlrpc.client.ServerProxy(URL + "/xmlrpc/2/object", allow_none=True)
ADMIN = common.authenticate(DB, ADMIN_PWD, ADMIN_PWD, {})

lines: list[str] = []
results: dict = {"date": datetime.now().isoformat(), "db": DB, "scenarios": []}


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def log(text: str = ""):
    lines.append(text)
    print(text, flush=True)


def call(model, method, uid, pwd, args=None, kwargs=None):
    # create() reçoit un dict unique : on le normalise en liste d'arguments.
    if isinstance(args, dict):
        args = [args]
    return models.execute_kw(DB, uid, pwd, model, method, args or [], kwargs or {})


def attempt(model, method, uid, pwd, args=None, kwargs=None):
    """Return (ok, value_or_error_message)."""
    try:
        return True, call(model, method, uid, pwd, args, kwargs)
    except Exception as exc:  # xmlrpc.client.Fault
        message = str(exc)
        # Le message utile est en fin de traceback (Odoo renvoie un traceback complet).
        return False, message[-160:].replace("\n", " ")


def xmlid_resid(module, name):
    recs = call(
        "ir.model.data", "search_read", ADMIN, ADMIN_PWD,
        [[("module", "=", module), ("name", "=", name)]],
        {"fields": ["res_id"]},
    )
    return recs[0]["res_id"] if recs else None


def set_param(key, value):
    call("ir.config_parameter", "set_param", ADMIN, ADMIN_PWD, [key, value])


def get_param(key, default=""):
    return call("ir.config_parameter", "get_param", ADMIN, ADMIN_PWD, [key, default])


def ensure_user(name, login, password, group_xmlids):
    gids = [xmlid_resid("ensiasd_course_summary", g) for g in group_xmlids]
    gids += [xmlid_resid("base", "group_user")]
    gids = [g for g in gids if g]
    found = call("res.users", "search", ADMIN, ADMIN_PWD, [[("login", "=", login)]])
    vals = {
        "name": name, "login": login, "password": password,
        "group_ids": [(6, 0, gids)], "company_id": 1, "active": True,
    }
    if found:
        # Les comptes existent déjà avec les bons groupes/mots de passe (run précédent).
        return found[0]
    else:
        uid = call("res.users", "create", ADMIN, ADMIN_PWD, vals)
    return uid


def record_scenario(category, name, expected, ok, detail, role=""):
    results["scenarios"].append({
        "category": category, "name": name, "role": role,
        "expected": expected, "passed": bool(ok), "detail": detail,
    })
    log(f"  [{'PASS' if ok else 'FAIL'}] {name} — {detail}")


# --------------------------------------------------------------------------- #
# Diagnostic du résumé par rapport au support source
# --------------------------------------------------------------------------- #
STOPWORDS = set("""
le la les un une des de du au aux et ou mais est sont ete etant ce cette ces
se sa son ses leur leurs nous vous ils elles je tu il elle on ne pas plus pour
par dans sur avec sans comme que qui quoi dont ou ouis ou bien tres peut etre
aussi encore ainsi lorsque avant apres entre sous chez a en y d l s c n t qu
""".split())


def words(text):
    return re.findall(r"[a-zà-ÿ]{4,}", (text or "").lower())


def stems(text):
    return {w[:5] for w in words(text)}


def diagnose(source, summary):
    src, sm = words(source), words(summary)
    src_set, src_stems = set(src), stems(source)
    sm_set, sm_stems = set(sm), stems(summary)

    freq = Counter(w for w in src if w not in STOPWORDS)
    keywords = [w for w, _ in freq.most_common(60)][:18]
    covered_exact = [w for w in keywords if w in sm_set]
    covered_stem = [w for w in keywords if w[:5] in sm_stems]

    # Mots du résumé absents du support (hors vocabulaire structural).
    structural = STOPWORDS | set("""
    resume resumes points cles concepts retenir demonstration mode configurez
    fournisseur reel extrait phrases informatives enregistre consulte etudiants
    chapitre cours support titre filiere semestre Analyse Synthese Introduction
    """.lower().split())
    extra = sorted(w for w in sm_set if w not in src_set and w not in structural)

    return {
        "source_words": len(src),
        "summary_words": len(sm),
        "compression": round(len(src) / max(len(sm), 1), 2),
        "keywords": keywords,
        "coverage_exact": round(len(covered_exact) / max(len(keywords), 1), 2),
        "coverage_stem": round(len(covered_stem) / max(len(keywords), 1), 2),
        "covered": covered_exact,
        "extra_terms": extra[:15],
        "extra_count": len(extra),
        "has_heading": bool(re.search(r"<h3|<strong|Résumé|Points clés", summary or "")),
        "has_bullets": bool(re.search(r"<li|^- |•", summary or "", re.M)),
    }


# --------------------------------------------------------------------------- #
# 1. Préparation des comptes et de la configuration
# --------------------------------------------------------------------------- #
log("=" * 78)
log("CAMPAGNE DE TESTS ENSIASD — ODOO 19 — " + datetime.now().strftime("%d/%m/%Y %H:%M"))
log("=" * 78)
log(f"Serveur : {URL} | Base : {DB} | Admin UID : {ADMIN}")

log("\n=== 1. CRÉATION DES COMPTES DE TEST ===")
uid_student = ensure_user("Étudiant Test", "etudiant.test@ensiasd.ma", "Test1234!",
                          ["group_ensiasd_student"])
uid_prof = ensure_user("Professeur Test", "prof.test@ensiasd.ma", "Test1234!",
                       ["group_ensiasd_professor"])
uid_manager = ensure_user("Admin ENSIASD Test", "admin.ensiasd@ensiasd.ma", "Test1234!",
                          ["group_ensiasd_manager", "group_system"])
log(f"  Étudiant  uid={uid_student} | Professeur uid={uid_prof} | Admin ENSIASD uid={uid_manager}")

for login, password, uid in [
    ("etudiant.test@ensiasd.ma", "Test1234!", uid_student),
    ("prof.test@ensiasd.ma", "Test1234!", uid_prof),
    ("admin.ensiasd@ensiasd.ma", "Test1234!", uid_manager),
]:
    # Vérification réelle : lecture de ses propres données avec son mot de passe.
    ok2, _ = attempt("res.users", "read", uid, password, [[uid]], {"fields": ["name"]})
    record_scenario("Comptes", f"Authentification {login}", "lecture OK", ok2,
                    f"uid={uid}", login)

log("\n=== 2. CONFIGURATION IA (mode démonstration d'abord) ===")
set_param("ensiasd.ai_provider", "mock")
set_param("ensiasd.ai_language", "Français")
record_scenario("Configuration", "Provider mock activé", "mock",
                get_param("ensiasd.ai_provider") == "mock",
                get_param("ensiasd.ai_provider"), "admin")

# --------------------------------------------------------------------------- #
# 3. Contrôle d'accès
# --------------------------------------------------------------------------- #
log("\n=== 3. CONTRÔLE D'ACCÈS PAR RÔLE ===")

# Cours de référence créé par le professeur, publié.
ref = call("ensiasd.course", "create", uid_prof, "Test1234!", {
    "name": "Contrôle d'accès — Cours publié", "filiere": "GI",
    "source_text": "Support de test pour les droits d'acces.", "student_visible": True,
})
hidden = call("ensiasd.course", "create", uid_prof, "Test1234!", {
    "name": "Contrôle d'accès — Cours masqué", "filiere": "GI",
    "source_text": "Support prive.", "student_visible": False,
})

# Lecture
ok, _ = attempt("ensiasd.course", "read", uid_student, "Test1234!",
                [[ref]], {"fields": ["name"]})
record_scenario("Droits", "Étudiant lit un cours publié", "autorisé", ok,
                "visible=True", "étudiant")
ok, val = attempt("ensiasd.course", "read", uid_student, "Test1234!",
                  [[hidden]], {"fields": ["name"]})
record_scenario("Droits", "Étudiant ne lit pas un cours masqué", "refusé", not ok,
                val[:90], "étudiant")

ok, _ = attempt("ensiasd.course", "read", uid_prof, "Test1234!",
                [[ref, hidden]], {"fields": ["name"]})
record_scenario("Droits", "Professeur lit ses cours (public + masqué)", "autorisé", ok,
                "2 cours", "professeur")

# Création / écriture / suppression
ok, val = attempt("ensiasd.course", "create", uid_student, "Test1234!",
                  {"name": "Tentative étudiant", "filiere": "GI"})
record_scenario("Droits", "Étudiant ne crée pas de cours", "refusé", not ok,
                val[:90], "étudiant")

ok, val = attempt("ensiasd.course", "write", uid_student, "Test1234!",
                  [[ref], {"name": "Modifié par étudiant"}])
record_scenario("Droits", "Étudiant ne modifie pas un cours", "refusé", not ok,
                val[:90], "étudiant")

ok, val = attempt("ensiasd.course", "unlink", uid_student, "Test1234!", [[ref]])
record_scenario("Droits", "Étudiant ne supprime pas un cours", "refusé", not ok,
                val[:90], "étudiant")

created_prof = call("ensiasd.course", "create", uid_prof, "Test1234!",
                    {"name": "Créé par professeur", "filiere": "GI"})
record_scenario("Droits", "Professeur crée un cours", "autorisé", bool(created_prof),
                f"id={created_prof}", "professeur")
ok, val = attempt("ensiasd.course", "write", uid_prof, "Test1234!",
                  [[created_prof], {"description": "modifié"}])
record_scenario("Droits", "Professeur modifie son cours", "autorisé", ok,
                "write OK" if ok else val[:110], "professeur")
ok, val = attempt("ensiasd.course", "unlink", uid_prof, "Test1234!", [[created_prof]])
record_scenario("Droits", "Professeur ne supprime pas (ACL)", "refusé", not ok,
                val[:90], "professeur")

created_admin = call("ensiasd.course", "create", uid_manager, "Test1234!",
                     {"name": "Créé par admin ENSIASD", "filiere": "MSI"})
ok, val = attempt("ensiasd.course", "write", uid_manager, "Test1234!",
                  [[created_admin], {"description": "admin"}])
record_scenario("Droits", "Admin ENSIASD crée et modifie", "autorisé",
                bool(created_admin) and ok,
                "CRUD complet" if ok else val[:110], "admin ENSIASD")
ok, _ = attempt("ensiasd.course", "unlink", uid_manager, "Test1234!", [[created_admin]])
record_scenario("Droits", "Admin ENSIASD supprime un cours", "autorisé", ok,
                "unlink OK", "admin ENSIASD")

# Paramètres : réservés aux administrateurs
ok, val = attempt("res.config.settings", "create", uid_student, "Test1234!",
                  {"ai_provider": "mock"})
record_scenario("Droits", "Étudiant n'accède pas aux paramètres IA", "refusé", not ok,
                val[:90], "étudiant")
ok, val = attempt("res.config.settings", "create", uid_prof, "Test1234!",
                  {"ai_provider": "mock"})
record_scenario("Droits", "Professeur n'accède pas aux paramètres IA", "refusé", not ok,
                val[:90], "professeur")

# Génération interdite à l'étudiant (call method on a published course)
ok, val = attempt("ensiasd.course", "action_generate_summary", uid_student, "Test1234!",
                  [[ref]])
record_scenario("Droits", "Étudiant ne génère pas de résumé", "refusé", not ok,
                val[:90], "étudiant")

# --------------------------------------------------------------------------- #
# 4. Scénarios d'erreur métier
# --------------------------------------------------------------------------- #
log("\n=== 4. SCÉNARIOS D'ERREUR ===")
empty_course = call("ensiasd.course", "create", uid_prof, "Test1234!",
                    {"name": "Erreur — sans support", "filiere": "GI"})
ok, val = attempt("ensiasd.course", "action_generate_summary", uid_prof, "Test1234!",
                  [[empty_course]])
record_scenario("Erreurs", "Génération sans support → UserError explicite",
                "exception métier", not ok, val[:110], "professeur")

# Erreur survenant dans le bloc try (format non pris en charge) → résumé d'erreur.
bad = call("ensiasd.course", "create", uid_prof, "Test1234!", {
    "name": "Erreur — IA sur support invalide", "filiere": "GI",
    "source_text": "Contenu texte disponible mais fournisseur injoignable.",
})
set_param("ensiasd.ai_provider", "openai")
set_param("ensiasd.ai_base_url", "http://127.0.0.1:9/v1")
set_param("ensiasd.ai_api_key", "clef-tests")
call("ensiasd.course", "action_generate_summary", uid_prof, "Test1234!", [[bad]])
errs = call("ensiasd.course.summary", "search_read", uid_prof, "Test1234!",
            [[("course_id", "=", bad)]], {"fields": ["status", "error_message"]})
record_scenario("Erreurs", "Fournisseur injoignable → résumé d'erreur journalisé",
                "status=error", bool(errs and errs[0]["status"] == "error"),
                (errs[0]["error_message"][:80] if errs else "aucun résumé"), "professeur")

unsupported = call("ensiasd.course", "create", uid_prof, "Test1234!", {
    "name": "Erreur — format inconnu", "filiere": "GI",
    "source_file": base64.b64encode(b"contenu").decode(),
    "source_filename": "support_inconnu.xyz",
})
ok, val = attempt("ensiasd.course", "action_extract_text", uid_prof, "Test1234!",
                  [[unsupported]])
record_scenario("Erreurs", "Format .xyz refusé à l'extraction", "exception", not ok,
                val[:90], "professeur")

empty_file = call("ensiasd.course", "create", uid_prof, "Test1234!", {
    "name": "Erreur — fichier vide", "filiere": "GI",
    "source_file": base64.b64encode(b"  \n \n").decode(),
    "source_filename": "support_vide.txt",
})
ok, val = attempt("ensiasd.course", "action_extract_text", uid_prof, "Test1234!",
                  [[empty_file]])
record_scenario("Erreurs", "Fichier vide refusé à l'extraction", "exception", not ok,
                val[:90], "professeur")

# --------------------------------------------------------------------------- #
# 5. Extraction + résumé pour TOUS les formats (IA réelle Ollama)
# --------------------------------------------------------------------------- #
log("\n=== 5. TESTS MULTI-FORMATS AVEC IA RÉELLE (OLLAMA) ===")
set_param("ensiasd.ai_provider", "ollama")
set_param("ensiasd.ai_base_url", "http://host.docker.internal:11434/v1")
set_param("ensiasd.ai_model", "qwen3.5:2b")
set_param("ensiasd.ai_extra_body", '{"reasoning_effort": "none"}')
set_param("ensiasd.ai_timeout", "300")
set_param("ensiasd.ai_max_chars", "12000")
log("  Configuration : ollama / qwen3.5:2b / reasoning_effort=none / timeout=300s")

FORMATS = [
    ("TXT",  "cours_python.txt",  "Programmation Python — TXT"),
    ("PDF",  "cours_python.pdf",  "Programmation Python — PDF"),
    ("DOCX", "cours_python.docx", "Programmation Python — DOCX"),
    ("MD",   "cours_python.md",   "Programmation Python — MD"),
    ("CSV",  "cours_python.csv",  "Programmation Python — CSV"),
    ("PDF",  "cours_bdd.pdf",     "Bases de données — PDF"),
    ("PDF",  "cours_erp.pdf",     "ERP et intégration — PDF"),
]

format_results = []
for ext, filename, title in FORMATS:
    path = SAMPLES / filename
    log(f"\n  --- {ext} : {filename} ---")
    cid = call("ensiasd.course", "create", uid_prof, "Test1234!", {
        "name": title, "filiere": "GI", "semester": "S1",
        "source_file": base64.b64encode(path.read_bytes()).decode(),
        "source_filename": filename,
    })
    ok, val = attempt("ensiasd.course", "action_extract_text", uid_prof, "Test1234!", [[cid]])
    record_scenario("Extraction", f"Extraction {ext} ({filename})", "texte non vide", ok,
                    val[:90] if not ok else "OK", "professeur")
    if not ok:
        continue
    source = call("ensiasd.course", "read", uid_prof, "Test1234!", [[cid]],
                  {"fields": ["source_text"]})[0]["source_text"] or ""
    log(f"     texte extrait : {len(source)} caractères / {len(words(source))} mots")

    started = time.time()
    ok, action = attempt("ensiasd.course", "action_generate_summary", uid_prof, "Test1234!", [[cid]])
    elapsed = round(time.time() - started, 1)
    summaries = call("ensiasd.course.summary", "search_read", uid_prof, "Test1234!",
                     [[("course_id", "=", cid)]],
                     {"fields": ["status", "provider", "model_name", "raw_text",
                                 "summary_text", "duration_ms", "source_word_count",
                                 "summary_word_count", "usage_prompt", "usage_completion",
                                 "error_message"], "order": "id desc", "limit": 1})
    sm = summaries[0] if summaries else {}
    record_scenario("Résumé IA", f"Génération {ext} ({filename})", "status=done",
                    ok and sm.get("status") == "done",
                    f"{elapsed}s | {sm.get('status')} | "
                    f"{str(sm.get('error_message') or '')[:70]}",
                    "professeur")
    diag = diagnose(source, sm.get("raw_text", ""))
    format_results.append({
        "format": ext, "file": filename, "title": title,
        "source_chars": len(source), "elapsed_s": elapsed, "summary": sm, "diagnosis": diag,
    })
    log(f"     résumé : {diag['summary_words']} mots | compression x{diag['compression']} "
        f"| couverture {int(diag['coverage_stem']*100)}% | terminologies hors source : {diag['extra_count']}")

# --------------------------------------------------------------------------- #
# 6. Mode démonstration (mock) — comparaison
# --------------------------------------------------------------------------- #
log("\n=== 6. MODE DÉMONSTRATION (MOCK) ===")
set_param("ensiasd.ai_provider", "mock")
mock_cid = call("ensiasd.course", "create", uid_prof, "Test1234!", {
    "name": "Comparaison — mode démo", "filiere": "GI",
    "source_text": SAMPLES.joinpath("cours_python.txt").read_text(encoding="utf-8"),
})
call("ensiasd.course", "action_generate_summary", uid_prof, "Test1234!", [[mock_cid]])
mock_sm = call("ensiasd.course.summary", "search_read", uid_prof, "Test1234!",
               [[("course_id", "=", mock_cid)]],
               {"fields": ["status", "provider", "raw_text", "source_word_count",
                           "summary_word_count", "duration_ms"], "limit": 1})[0]
mock_diag = diagnose(SAMPLES.joinpath("cours_python.txt").read_text(encoding="utf-8"),
                     mock_sm.get("raw_text", ""))
record_scenario("Résumé IA", "Mode mock génère un résumé", "provider=mock, status=done",
                mock_sm.get("provider") == "mock" and mock_sm.get("status") == "done",
                f"{mock_diag['summary_words']} mots", "professeur")
log(f"  mock : {mock_diag['summary_words']} mots | couverture {int(mock_diag['coverage_stem']*100)}% "
    f"| durée {mock_sm.get('duration_ms')} ms")

# Résumé visible par l'étudiant
ok, val = attempt("ensiasd.course.summary", "search_read", uid_student, "Test1234!",
                  [[("course_id", "=", mock_cid)]], {"fields": ["name", "raw_text"]})
record_scenario("Droits", "Étudiant consulte le résumé publié", "lecture OK",
                ok and bool(val), f"{len(val) if ok else 0} résumé(s)", "étudiant")

# --------------------------------------------------------------------------- #
# 7. Synthèse
# --------------------------------------------------------------------------- #
passed = sum(1 for s in results["scenarios"] if s["passed"])
total = len(results["scenarios"])
results["format_results"] = format_results
results["mock_diagnosis"] = mock_diag
results["summary"] = {"passed": passed, "total": total,
                      "rate": round(passed / max(total, 1) * 100, 1)}

log("\n" + "=" * 78)
log(f"RÉSULTAT GLOBAL : {passed}/{total} scénarios réussis ({results['summary']['rate']}%)")
log("=" * 78)

(RESULTS / "e2e_results.json").write_text(
    json.dumps(results, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
(RESULTS / "e2e_console.txt").write_text("\n".join(lines), encoding="utf-8")
log(f"\nRésultats enregistrés dans {RESULTS}")
