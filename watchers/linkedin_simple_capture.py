#!/usr/bin/env python3
"""
LinkedIn Simple Capture

Opens LinkedIn, waits 45 seconds for you to navigate to notifications,
then automatically reads and captures notifications with priority keywords.
"""

import os
import sys
import re
from pathlib import Path
from datetime import datetime
from typing import Dict, List
import json
import time

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("[ERROR] Playwright not installed")
    sys.exit(1)

# Priority keywords for LinkedIn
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

def create_inbox_file(notification_data: Dict[str, str], vault_path: Path) -> bool:
    """Create inbox file for LinkedIn notification."""
    try:
        inbox_path = vault_path / "Inbox"
        inbox_path.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
        author_safe = sanitize_filename(notification_data['author'])
        notif_type = sanitize_filename(notification_data['type'])
        filename = f"LI_{timestamp}_{notif_type}_{author_safe}.md"
        filepath = inbox_path / filename

        matched_keywords = extract_matched_keywords(notification_data['content'])
        keywords_str = ', '.join(matched_keywords) if matched_keywords else 'general'

        content = f"""---
source: linkedin
type: {notification_data['type']}
priority: {notification_data['priority']}
timestamp: {notification_data['timestamp']}
status: pending
author: {notification_data['author']}
keywords: {keywords_str}
---

# LinkedIn {notification_data['type'].title()}: {notification_data['author']}

**Received**: {notification_data['timestamp']}
**Priority**: {notification_data['priority'].upper()}
**Keywords Matched**: {keywords_str}

---

## Notification Content

{notification_data['content']}

---

## Context

This LinkedIn notification was flagged as {notification_data['priority']} priority.

**From**: {notification_data['author']}
**Source**: LinkedIn
**Captured**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

---

## Recommended Actions

- [ ] Review notification details
- [ ] Check sender's LinkedIn profile
- [ ] Determine appropriate response
- [ ] Take necessary action
- [ ] Follow up if needed

---

*Captured by LinkedIn Simple Capture on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}*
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
    processed_file = vault_path / ".linkedin_processed.json"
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
    processed_file = vault_path / ".linkedin_processed.json"
    try:
        with open(processed_file, 'w', encoding='utf-8') as f:
            json.dump({'processed': list(processed)}, f, indent=2)
    except Exception as e:
        print(f"  [WARN] Could not save: {e}")

def capture_notifications():
    """Capture LinkedIn notifications."""

    print("="*60)
    print("LinkedIn Simple Capture")
    print("="*60)
    print()

    vault_path = Path.cwd()
    session_path = vault_path / '.linkedin_browser_data'
    processed = load_processed_notifications(vault_path)
    stats = {'captured': 0, 'skipped': 0}

    with sync_playwright() as p:
        print("[1/4] Launching browser...")
        context = p.chromium.launch_persistent_context(
            user_data_dir=str(session_path),
            headless=False,
            args=['--disable-blink-features=AutomationControlled']
        )

        page = context.pages[0] if context.pages else context.new_page()

        print("[2/4] Navigating to LinkedIn...")
        page.goto('https://www.linkedin.com/notifications/', wait_until='domcontentloaded')

        print("[3/4] Waiting for LinkedIn to load...")
        try:
            # Wait for either login form or notifications page
            page.wait_for_selector('input[type="email"], div[class*="notifications"]', timeout=120000)
            print("      [OK] LinkedIn loaded")
        except:
            print("      [ERROR] Timeout")
            context.close()
            return stats

        print()
        print("="*60)
        print("ACTION REQUIRED IN BROWSER")
        print("="*60)
        print()
        print("You have 45 SECONDS to:")
        print("1. Log in to LinkedIn (if not already logged in)")
        print("2. Navigate to Notifications page")
        print("3. Make sure notifications are visible")
        print()
        print("The script will automatically continue after 45 seconds...")
        print()

        # Countdown
        for i in range(45, 0, -5):
            print(f"  {i} seconds remaining...")
            time.sleep(5)

        print()
        print("[4/4] Reading notifications...")
        print()

        notifications = []

        try:
            # Try multiple notification selectors
            notification_selectors = [
                'li[class*="notification-card"]',
                'div[class*="notification-card"]',
                'li[data-finite-scroll-hotkey]',
                'div[class*="notifications-list"] > div',
            ]

            notification_elements = []
            for selector in notification_selectors:
                try:
                    elements = page.query_selector_all(selector)
                    if len(elements) > 0:
                        notification_elements = elements
                        print(f"  Found {len(elements)} notifications using: {selector}")
                        break
                except:
                    continue

            if not notification_elements:
                print("  [ERROR] No notifications found with any selector")
                print("  [INFO] Trying alternative approach...")

                # Try to get all notification text
                try:
                    all_text = page.query_selector_all('span[class*="notification"]')
                    print(f"  Found {len(all_text)} text elements")

                    for elem in all_text[-10:]:  # Last 10 elements
                        try:
                            text = elem.inner_text()
                            if text and len(text) > 10:
                                # Determine priority
                                priority = 'high' if contains_priority_keywords(text) else 'medium'

                                notification_id = f"linkedin_{text[:50]}_{len(text)}"
                                if notification_id not in processed:
                                    notifications.append({
                                        'author': 'LinkedIn User',
                                        'type': 'notification',
                                        'content': text,
                                        'timestamp': datetime.now().isoformat(),
                                        'priority': priority,
                                        'notification_id': notification_id
                                    })
                                    processed.add(notification_id)
                                    print(f"  [MATCH] Found: {text[:50]}...")
                        except:
                            continue
                except Exception as e:
                    print(f"  [ERROR] Alternative approach failed: {e}")

            else:
                # Process notifications
                recent = notification_elements[-20:] if len(notification_elements) > 20 else notification_elements

                for notif_elem in recent:
                    try:
                        # Get notification text
                        text = notif_elem.inner_text()

                        if text and len(text) > 10:
                            # Try to extract author
                            author = "LinkedIn User"
                            author_selectors = [
                                'span[class*="actor-name"]',
                                'strong',
                                'span[class*="name"]',
                            ]

                            for auth_sel in author_selectors:
                                try:
                                    auth_elem = notif_elem.query_selector(auth_sel)
                                    if auth_elem:
                                        author_text = auth_elem.inner_text()
                                        if author_text and len(author_text) > 0:
                                            author = author_text
                                            break
                                except:
                                    continue

                            # Determine notification type
                            notif_type = 'notification'
                            if 'commented' in text.lower():
                                notif_type = 'comment'
                            elif 'message' in text.lower():
                                notif_type = 'message'
                            elif 'connection' in text.lower():
                                notif_type = 'connection'
                            elif 'mentioned' in text.lower():
                                notif_type = 'mention'

                            # Determine priority
                            priority = 'high' if contains_priority_keywords(text) else 'medium'

                            notification_id = f"{author}_{text[:50]}_{len(text)}"
                            if notification_id not in processed:
                                notifications.append({
                                    'author': author,
                                    'type': notif_type,
                                    'content': text,
                                    'timestamp': datetime.now().isoformat(),
                                    'priority': priority,
                                    'notification_id': notification_id
                                })
                                processed.add(notification_id)
                                print(f"  [MATCH] {notif_type.upper()}: {author}")
                    except:
                        continue

        except Exception as e:
            print(f"  [ERROR] Error reading notifications: {e}")

        print()
        print(f"  Total notifications found: {len(notifications)}")
        print()

        # Create inbox files
        if notifications:
            print("Creating inbox files...")
            for notif in notifications:
                if create_inbox_file(notif, vault_path):
                    stats['captured'] += 1

            save_processed_notifications(vault_path, processed)
        else:
            print("[INFO] No new notifications found")

        print()
        print("Waiting 10 seconds before closing browser...")
        time.sleep(10)

        context.close()

    return stats

def main():
    """Main entry point."""
    stats = capture_notifications()

    print()
    print("="*60)
    print("Summary")
    print("="*60)
    print(f"[OK] Captured: {stats['captured']}")
    print(f"[SKIP] Skipped: {stats['skipped']}")
    print("="*60)

    if stats['captured'] > 0:
        print()
        print(f"[INFO] {stats['captured']} notification(s) added to /Inbox")
        print("[INFO] Check Inbox/ folder for captured notifications")

if __name__ == "__main__":
    main()
