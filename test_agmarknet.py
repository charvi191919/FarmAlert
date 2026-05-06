#!/usr/bin/env python
"""Test Agmarknet API connection"""
import requests
import json

api_key = "579b464db66ec23bdd00000121a9f6a1fd354c0072e6fd5f9e1a57ab"
base_url = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"

params = {
    'api-key': api_key,
    'format': 'json',
    'limit': 5
}

print("Testing Agmarknet API Connection...")
print(f"URL: {base_url}")
print(f"API Key: {api_key[:20]}...")
print()

try:
    response = requests.get(base_url, params=params, timeout=10)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        records = data.get('records', [])
        print(f"✅ API Connection: SUCCESS")
        print(f"Records fetched: {len(records)}")
        
        if records:
            print(f"\nSample Data:")
            record = records[0]
            print(f"  Commodity: {record.get('commodity')}")
            print(f"  Market: {record.get('market')}")
            print(f"  State: {record.get('state')}")
            print(f"  Min Price: ₹{record.get('min_price')}")
            print(f"  Max Price: ₹{record.get('max_price')}")
            print(f"  Modal Price: ₹{record.get('modal_price')}")
    else:
        print(f"❌ API Error: {response.status_code}")
        print(f"Response: {response.text[:300]}")
        
except Exception as e:
    print(f"❌ Connection Error: {str(e)}")
