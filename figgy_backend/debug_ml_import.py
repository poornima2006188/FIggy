#!/usr/bin/env python
"""Debug ML routes import"""

try:
    print("Attempting to import ml_scoring...")
    from app.routes.ml_scoring import ml_bp
    print("✅ Import successful")
    print(f"Blueprint: {ml_bp.name}")
    print(f"URL prefix: {ml_bp.url_prefix}")
except Exception as e:
    print(f"❌ Import failed: {e}")
    import traceback
    traceback.print_exc()

# Also test if app initializes correctly
print("\n--- Testing app initialization ---")
try:
    from app import create_app
    app = create_app()
    print("✅ App created successfully")
    
    # List all registered routes
    print("\nRegistered routes:")
    for rule in app.url_map.iter_rules():
        if 'ml' in str(rule):
            print(f"  {rule} -> {rule.endpoint}")
except Exception as e:
    print(f"❌ App creation failed: {e}")
    import traceback
    traceback.print_exc()
