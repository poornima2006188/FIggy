#!/usr/bin/env python
"""Test if static claims are loaded"""

import time
import requests
import json

time.sleep(2)

# Get claims for the demo worker
r = requests.get('http://localhost:5000/api/claim/list/w_demo_worker')
print('Status:', r.status_code)
data = r.json()
print(f'Total claims: {data.get("total_claims", 0)}')

if 'claims' in data and data['claims']:
    print(f'\nFound {len(data["claims"])} claims:')
    for claim in data['claims']:
        print(f'  - {claim.get("claim_id")}: {claim.get("status")} (Loss: ₹{claim.get("estimated_loss")})')
else:
    print('No claims found')
    print(json.dumps(data, indent=2))
