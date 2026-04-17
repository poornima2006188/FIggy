#!/usr/bin/env python
"""Check if seeded claims are in the database"""

from app import create_app
app = create_app()

with app.app_context():
    from app.models import db_handler, memory_claims
    
    print("="*70)
    print("CHECKING DATABASE FOR SEEDED CLAIMS")
    print("="*70)
    
    # Check in-memory storage
    print(f"\nMemory claims (list): {len(memory_claims)} items")
    if memory_claims:
        for claim in memory_claims:
            claim_id = claim.get('claim_id', 'unknown')
            worker = claim.get('worker_id', 'unknown')
            status = claim.get('status', 'unknown')
            print(f"  - {claim_id} (worker: {worker}, status: {status})")
    
    # Get all claims from db_handler
    print("\nUsing db_handler.get_all_claims():")
    all_claims = db_handler.get_all_claims()
    print(f'Total claims: {len(all_claims)}')
    
    if all_claims:
        for c in all_claims:
            print(f"  - {c.get('claim_id')} (worker: {c.get('worker_id')}, status: {c.get('status')})")
    
    # Try to find w_demo_worker claims specifically
    print("\nUsing db_handler.get_claims_by_worker('w_demo_worker'):")
    demo_claims = db_handler.get_claims_by_worker('w_demo_worker')
    print(f'Claims for w_demo_worker: {len(demo_claims)}')
    
    if demo_claims:
        for c in demo_claims:
            print(f"  - {c.get('claim_id')} (status: {c.get('status')})")
    else:
        print("No claims found")
        
    # Debug: Check if USE_DB is true
    print(f"\nUSE_DB config: {app.config.get('USE_DB', 'NOT SET')}")
