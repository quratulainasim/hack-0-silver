#!/usr/bin/env python3
"""
Example: How to Use .env File for Credentials

This script demonstrates loading credentials from .env file
and using them with Gmail, LinkedIn, and WhatsApp integrations.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

print("="*60)
print("CREDENTIALS LOADED FROM .ENV FILE")
print("="*60)
print()

# ============================================================
# GMAIL CREDENTIALS
# ============================================================
print("[GMAIL]")
gmail_client_id = os.getenv('GMAIL_CLIENT_ID')
gmail_client_secret = os.getenv('GMAIL_CLIENT_SECRET')
gmail_refresh_token = os.getenv('GMAIL_REFRESH_TOKEN')

print(f"  Client ID: {gmail_client_id[:20]}...")
print(f"  Client Secret: {gmail_client_secret[:20]}...")
print(f"  Refresh Token: {gmail_refresh_token[:20]}...")
print()

# ============================================================
# LINKEDIN CREDENTIALS
# ============================================================
print("[LINKEDIN]")
linkedin_client_id = os.getenv('LINKEDIN_CLIENT_ID')
linkedin_client_secret = os.getenv('LINKEDIN_CLIENT_SECRET')
linkedin_access_token = os.getenv('LINKEDIN_ACCESS_TOKEN')

print(f"  Client ID: {linkedin_client_id}")
print(f"  Client Secret: {linkedin_client_secret[:20]}...")
print(f"  Access Token: {linkedin_access_token[:20]}...")
print(f"  Token Expires: {os.getenv('LINKEDIN_TOKEN_EXPIRES_DAYS')} days")
print()

# ============================================================
# WHATSAPP CONFIGURATION
# ============================================================
print("[WHATSAPP]")
whatsapp_session = os.getenv('WHATSAPP_SESSION_PATH')
whatsapp_keywords = os.getenv('WHATSAPP_PRIORITY_KEYWORDS')

print(f"  Session Path: {whatsapp_session}")
print(f"  Priority Keywords: {whatsapp_keywords}")
print()

# ============================================================
# WORKFLOW CONFIGURATION
# ============================================================
print("[WORKFLOW]")
inbox_path = os.getenv('INBOX_PATH')
needs_action_path = os.getenv('NEEDS_ACTION_PATH')
approved_path = os.getenv('APPROVED_PATH')

print(f"  Inbox: {inbox_path}")
print(f"  Needs Action: {needs_action_path}")
print(f"  Approved: {approved_path}")
print()

# ============================================================
# USAGE EXAMPLES
# ============================================================
print("="*60)
print("USAGE EXAMPLES")
print("="*60)
print()

print("1. Send Gmail:")
print("   from gmail_api import GmailAPI")
print("   api = GmailAPI(")
print("       client_id=os.getenv('GMAIL_CLIENT_ID'),")
print("       client_secret=os.getenv('GMAIL_CLIENT_SECRET'),")
print("       refresh_token=os.getenv('GMAIL_REFRESH_TOKEN')")
print("   )")
print()

print("2. Post to LinkedIn:")
print("   from linkedin_api import LinkedInAPI")
print("   api = LinkedInAPI(os.getenv('LINKEDIN_ACCESS_TOKEN'))")
print("   api.post_update('Your message')")
print()

print("3. Access Workflow Paths:")
print("   inbox = Path(os.getenv('INBOX_PATH'))")
print("   files = list(inbox.glob('*.md'))")
print()

print("="*60)
print("All credentials loaded successfully!")
print("="*60)
