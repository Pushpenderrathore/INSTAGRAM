"""
Run this ONCE locally to generate a session file, then store it as a GitHub Secret.
Usage: python generate_session.py
"""

import os
import base64
import json
from instagrapi import Client

USERNAME = os.environ.get("INSTAGRAM_USERNAME") or input("Instagram username: ")
PASSWORD = os.environ.get("INSTAGRAM_PASSWORD") or input("Instagram password: ")

print("Logging in...")
cl = Client()
cl.login(USERNAME, PASSWORD)
cl.dump_settings("session.json")

encoded = base64.b64encode(open("session.json", "rb").read()).decode()
print("\n✅ Session saved to session.json")
print("\n── Copy this value and save it as GitHub Secret INSTAGRAM_SESSION ──\n")
print(encoded)
print("\n────────────────────────────────────────────────────────────────────\n")
print("Run: gh secret set INSTAGRAM_SESSION --body '<paste above>'")
