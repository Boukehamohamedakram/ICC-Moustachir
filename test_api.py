#!/usr/bin/env python3
import requests
import json

# Get token
login_url = "http://localhost:8000/api/v1/auth/login"
login_data = {"username": "admin@moustachir.dz", "password": "admin_password_2026"}
login_resp = requests.post(login_url, data=login_data)
print(f"Login status: {login_resp.status_code}")

token = login_resp.json().get("access_token")
print(f"Token: {token[:20]}...")

# Get summary
headers = {"Authorization": f"Bearer {token}"}
summary_url = "http://localhost:8000/api/v1/kpis/summary"
summary_resp = requests.get(summary_url, headers=headers)
print(f"Summary status: {summary_resp.status_code}")

data = summary_resp.json()
print(json.dumps(data, indent=2))
