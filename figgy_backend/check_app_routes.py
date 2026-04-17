#!/usr/bin/env python
"""Check if the app from run.py context has ML routes"""

# Simulate what run.py does
from app import create_app
app = create_app()

print("Checking if ML routes are registered in app from run context...")
print("\nAll registered routes with 'ml' in name:")

has_ml_routes = False
for rule in app.url_map.iter_rules():
    if 'ml' in str(rule):
        print(f"  ✅ {rule.rule} -> {rule.endpoint}")
        has_ml_routes = True

if not has_ml_routes:
    print("  ❌ NO ML ROUTES FOUND!")
    print("\nDEBUGGING: Let's check what happened during app init...")
    print("\nAll registered blueprints:")
    for name, bp in app.blueprints.items():
        print(f"  {name}")

print("\nAll routes in app:")
for rule in app.url_map.iter_rules():
    print(f"  {rule.rule} -> {rule.endpoint}")
