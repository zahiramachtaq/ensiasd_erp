#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test Ollama speed through Odoo XML-RPC."""

import xmlrpc.client
import time

m = xmlrpc.client.ServerProxy('http://localhost:8069/xmlrpc/2/object', allow_none=True)

# Create a quick test course with source text
cid = m.execute_kw('ensiasd_e2e', 6, 'Test1234!', 'ensiasd.course', 'create', [[
    {'name': 'Test Vitesse IA', 'filiere': 'GI', 'semester': 'S1',
     'source_text': 'Python est un langage de programmation interprete, de haut niveau et a typage dynamique. Gufo van Rossum a cree ce langage. Il est ideal pour debuter en programmation.'
    }
]])
print('Course created:', cid)

# Generate summary
start = time.time()
ok = m.execute_kw('ensiasd_e2e', 6, 'Test1234!', 'ensiasd.course', 'action_generate_summary', [[cid]])
elapsed = time.time() - start
print('Generate summary OK:', ok, '- elapsed', round(elapsed, 1), 's')

# Read the summary
summaries = m.execute_kw('ensiasd_e2e', 6, 'Test1234!', 'ensiasd.course.summary', 'search_read', [[('course_id', '=', cid)]], {'fields': ['raw_text', 'provider', 'model_name', 'summary_word_count', 'duration_ms']})
sm = summaries[0]
print('Summary status:', sm.get('status'))
print('Provider:', sm.get('provider'))
print('Model:', sm.get('model_name'))
print('Summary words:', sm.get('summary_word_count'))
print('Duration ms (Odoo measured):', sm.get('duration_ms'))
print('Raw text preview:', (sm.get('raw_text') or '')[:120])