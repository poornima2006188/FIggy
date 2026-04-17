#!/usr/bin/env python
"""Verify demo.py endpoints are registered"""

from app import create_app

app = create_app()

print("Registered demo routes:")
for rule in app.url_map.iter_rules():
    if 'demo' in str(rule):
        print(f"  {rule.rule} -> {rule.endpoint}")

print("\nAll /api/demo routes:")
for rule in app.url_map.iter_rules():
    if '/api/demo' in str(rule):
        print(f"  {rule.rule} ({rule.methods})")
