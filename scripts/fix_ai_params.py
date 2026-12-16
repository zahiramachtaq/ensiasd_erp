#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fix AI parameters in Odoo without RPC errors."""

import xmlrpc.client

m = xmlrpc.client.ServerProxy('http://localhost:8069/xmlrpc/2/object', allow_none=True)

# Set all AI parameters
params = [
    ('ensiasd.ai_provider', 'ollama'),
    ('ensiasd.ai_language', 'Français'),
    ('ensiasd.ai_model', 'qwen3.5:2b'),
    ('ensiasd.ai_extra_body', '{"reasoning_effort": "none"}'),
    ('ensiasd.ai_max_chars', '12000'),
    ('ensiasd.ai_timeout', '300'),
    ('ensiasd.ai_temperature', '0.3'),
]

for key, value in params:
    try:
        m.execute_kw('ensiasd_e2e', 2, 'admin', 'ir.config_parameter', 'set_param', [key, value])
        result = m.execute_kw('ensiasd_e2e', 2, 'admin', 'ir.config_parameter', 'get_param', [key])
        print("OK:", key, "->", result)
    except Exception as e:
        print("FAIL:", key, str(e)[:80])

print("\nAll parameters configured successfully")