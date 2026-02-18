#!/usr/bin/env python3
"""
LinkedIn API Notification Watcher

Fetches LinkedIn notifications via API and creates inbox files for processing.
"""

import os
import sys
import json
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, List
import re

# Add executor path for linkedin_api import
sys.path.insert(0, str(Path(__file__).parent / '.claude' / 'skills' / 'executor'))

try:
    from linkedin_api import LinkedInAPI
except ImportError:
    print("[ERROR] Could not import linkedin_api module")
    sys.exit(1)


# Priority keywords
PRIORITY_KEYWORDS = ['urgent', 'asap', 'opportunity', 'partnership', 'collaboration', 'lead', 'meeting', 'project', 'interested', 'discuss']


def sanitize_filename(text: str) -> str:
    """Sanitize text for filename."""
    text = re.sub(r'[<>:"/\\|?*]', '', text)
    text = re.sub(r'[\s_]+', '-', text)
    text = re.sub(r'-+', '-', text)
    return text.strip('-')[:50].lower()


def contains_priority_keywords(text: str) -> bool:
    """Check if text contains priority keywords."""
    text_lower = text.lower()
    return any(keyword in text_lower for keyword in PRIORITY_KEYWORDS)


def extract_matched_keywords(text: str) -> List[str]:
    """Extract matched keywords."""
    text_lower = text.lower()
    return [keyword for keyword in PRIORITY_KEYWORDS if keyword in text_lower]


def assess_priority(notification_type: str, content: str) -> str:
    """
    Assess notification priority.

    Args:
        notification_type: Type of notification
        content: Notification content

    Returns:
        Priority level: 'high' or 'medium'
    """
    # High priority types
    high_priority_types = ['MESSAGE', 'COMMENT', 'MENTION', 'CONNECTION_REQUEST', 'LEAD']

    if notification_type.upper() in high_priority_types:
        return 'high'

    if contains_priority_keywords(content):
        return 'high'

    return 'medium'


def create_inbox_file(notification_data: Dict[str, str], vault_path: Path) -> bool:
    """Create inbox file for LinkedIn notification."""
    try:
        inbox_path = vault_path / "Inbox"
        inbox_path.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
        author_safe = sanitize_filename(notification_data.get('author', 'unknown'))
        notif_type = sanitize_filename(notification_data.get('type', 'notification'))
        filename = f"LI_{timestamp}_{notif_type}_{author_safe}.md"
        filepath = inbox_path / filename

        matched_keywords = extract_matched_keywords(notification_data.get('content', ''))
        keywords_str = ', '.join(matched_keywords) if matched_keywords else 'general'

        content = f"""---
source: linkedin
type: {notification_data.get('type', 'notification')}
priority: {notification_data.get('priority', 'medium')}
timestamp: {notification_data.get('timestamp', datetime.now().isoformat())}
status: pending
author: {notification_data.get('author', 'Unknown')}
author_url: {notification_data.get('author_url', '')}
keywords: {keywords_str}
---

# LinkedIn {notification_data.get('type', 'Notification').title()}: {notification_data.get('author', 'Unknown')}

**Received**: {notification_data.get('timestamp', datetime.now().strftime('%Y-%m-%d %H:%M'))}
**Priority**: {notification_data.get('priority', 'medium').upper()}
**Keywords Matched**: {keywords_str}

---

## Notification Content

{notification_data.get('content', '[No content]')}

---

## Context

This LinkedIn notification was flagged as {notification_data.get('priority', 'medium')} priority.

**From**: {notification_data.get('author', 'Unknown')}
**Profile**: {notification_data.get('author_url', 'Not provided')}
**Source**: LinkedIn API
**Captured**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

---

## Recommended Actions

- [ ] Review notification details
- [ ] Check sender's LinkedIn profile
- [ ] Determine appropriate response
- [ ] Take necessary action
- [ ] Follow up if needed

---

*Captured by LinkedIn API Watcher on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}*
"""

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)

        print(f"  [OK] Created: {filename}")
        return True

    except Exception as e:
        print(f"  [ERROR] Failed to create file: {e}")
        return False


def load_processed_notifications(vault_path: Path) -> set:
    """Load processed notification IDs."""
    processed_file = vault_path / ".linkedin_api_processed.json"
    if processed_file.exists():
        try:
            with open(processed_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return set(data.get('processed', []))
        except:
            return set()
    return set()


def save_processed_notifications(vault_path: Path, processed: set):
    """Save processed notification IDs."""
    processed_file = vault_path / ".linkedin_api_processed.json"
    try:
        with open(processed_file, 'w', encoding='utf-8') as f:
            json.dump({'processed': list(processed)}, f, indent=2)
    except Exception as e:
        print(f"  [WARN] Could not save: {e}")


def parse_notification(notif: Dict) -> Dict[str, str]:
    """
    Parse LinkedIn API notification into standardized format.

    Args:
        notif: Raw notification from LinkedIn API

    Returns:
        Parsed notification dictionary
    """
    # Extract notification details
    # Note: LinkedIn API notification structure may vary
    notification_id = notif.get('id', str(hash(str(notif))))

    # Try to extract actor/author information
    actor = notif.get('actor', {})
    author = actor.get('name', {}).get('text', 'LinkedIn User')
    author_url = actor.get('navigationUrl', '')

    # Extract content
    content_text = notif.get('text', {}).get('text', '')
    if not content_text:
        content_text = str(notif.get('message', 'Notification'))

    # Determine notification type
    notif_type = notif.get('type', 'notification')

    # Assess priority
    priority = assess_priority(notif_type, content_text)

    return {
        'notification_id': notification_id,
        'author': author,
        'author_url': author_url,
        'type': notif_type,
        'content': content_text,
        'timestamp': datetime.now().isoformat(),
        'priority': priority
    }


def watch_linkedin(vault_path: Path, check_interval: int = 900):
    """
    Watch LinkedIn for new notifications.

    Args:
        vault_path: Path to vault directory
        check_interval: Seconds between checks (default: 900 = 15 minutes)
    """
    print("="*60)
    print("LinkedIn API Notification Watcher")
    print("="*60)
    print()

    # Get access token
    access_token = os.environ.get('LINKEDIN_ACCESS_TOKEN')
    if not access_token:
        print("[ERROR] LINKEDIN_ACCESS_TOKEN environment variable not set")
        print()
        print("Please run: python linkedin_oauth_setup.py")
        print()
        sys.exit(1)

    # Initialize API client
    api = LinkedInAPI(access_token)

    # Test connection
    print("[INFO] Testing LinkedIn API connection...")
    profile = api.get_profile()

    if not profile:
        print("[ERROR] Failed to connect to LinkedIn API")
        print("[INFO] Your access token may be expired")
        print("[INFO] Run: python linkedin_oauth_setup.py")
        sys.exit(1)

    print(f"[OK] Connected as: {profile.get('localizedFirstName', 'Unknown')} {profile.get('localizedLastName', '')}")
    print(f"[INFO] Vault: {vault_path.absolute()}")
    print(f"[INFO] Check Interval: {check_interval} seconds")
    print()

    processed = load_processed_notifications(vault_path)
    iteration = 0

    try:
        while True:
            iteration += 1
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            print(f"[{timestamp}] Check #{iteration}")
            print("-"*60)

            # Fetch notifications
            print("  Fetching LinkedIn notifications...")
            notifications = api.get_notifications(count=20)

            if not notifications:
                print("  [INFO] No new notifications")
            else:
                print(f"  [INFO] Found {len(notifications)} notification(s)")

                new_count = 0
                for notif in notifications:
                    parsed = parse_notification(notif)
                    notif_id = parsed['notification_id']

                    if notif_id not in processed:
                        if create_inbox_file(parsed, vault_path):
                            processed.add(notif_id)
                            new_count += 1

                if new_count > 0:
                    save_processed_notifications(vault_path, processed)
                    print(f"  [OK] Captured {new_count} new notification(s)")
                else:
                    print("  [INFO] All notifications already processed")

            print(f"  Next check in {check_interval} seconds...")
            print()
            time.sleep(check_interval)

    except KeyboardInterrupt:
        print()
        print("[INFO] LinkedIn watcher stopped by user")
        sys.exit(0)
    except Exception as e:
        print()
        print(f"[ERROR] Error in LinkedIn watcher: {e}")
        sys.exit(1)


def main():
    """Main entry point."""
    vault_path = Path.cwd()

    # Get check interval from environment or use default (15 minutes)
    check_interval = int(os.environ.get('LINKEDIN_CHECK_INTERVAL', 900))

    # Start watching
    watch_linkedin(vault_path, check_interval)


if __name__ == "__main__":
    main()
