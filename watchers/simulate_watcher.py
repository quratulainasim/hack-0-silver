#!/usr/bin/env python3
"""
Simulate Watcher Script - Test File Generator

This script simulates what your Watcher scripts would do by creating
sample markdown files in the Inbox folder with proper frontmatter.

Usage:
    python simulate_watcher.py [--count N] [--type TYPE]
"""

import os
import argparse
from datetime import datetime

# Sample content templates for different types
TEMPLATES = {
    "notification": {
        "title": "System Backup Completed",
        "content": """Automated backup completed successfully.

**Details:**
- Files backed up: 1,247
- Total size: 2.3 GB
- Duration: 12 minutes
- Status: Success
"""
    },
    "alert": {
        "title": "Security Alert: Failed Login Attempts",
        "content": """Multiple failed login attempts detected on admin account.

**Alert Details:**
- Account: admin@company.com
- Failed attempts: 5
- Source IP: 192.168.1.unknown
- Time: 02:45 AM - 02:50 AM
- Status: Account temporarily locked

**Recommended Action:**
Review security logs and verify account integrity.
"""
    },
    "task": {
        "title": "Urgent: Review Q1 Budget Report",
        "content": """The Q1 budget report has been finalized and requires your review and approval.

**Action Required:**
- Review attached financial summary
- Approve or request revisions
- Deadline: End of business today

**Key Figures:**
- Total spend: $125,000
- Variance: +3% over budget
- Requires executive sign-off
"""
    },
    "report": {
        "title": "Weekly Performance Report",
        "content": """Summary of key metrics for week ending {date}.

**Highlights:**
- Sales: Up 12% from last week
- Customer satisfaction: 94%
- Support tickets resolved: 87/92
- New customer signups: 23

**Areas of Concern:**
- Server response time increased by 200ms
- Two team members out sick

**Next Week Focus:**
- Optimize database queries
- Launch new marketing campaign
"""
    }
}

PRIORITIES = {
    "notification": "low",
    "alert": "high",
    "task": "high",
    "report": "medium"
}


def create_markdown_file(inbox_path, file_type, index=1):
    """Create a markdown file in the Inbox folder."""

    today = datetime.now().strftime("%Y-%m-%d")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    # Get template
    template = TEMPLATES.get(file_type, TEMPLATES["notification"])
    priority = PRIORITIES.get(file_type, "medium")

    # Create filename
    filename = f"{file_type}_{timestamp}_{index}.md"
    filepath = os.path.join(inbox_path, filename)

    # Create frontmatter
    frontmatter = f"""---
type: {file_type}
priority: {priority}
status: new
received: {today}
---

"""

    # Create content
    content = f"# {template['title']}\n\n{template['content'].format(date=today)}"

    # Write file
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(frontmatter + content)

    return filename


def main():
    parser = argparse.ArgumentParser(
        description='Simulate Watcher scripts by creating test markdown files in Inbox'
    )
    parser.add_argument(
        '--count',
        type=int,
        default=1,
        help='Number of files to create (default: 1)'
    )
    parser.add_argument(
        '--type',
        choices=['notification', 'alert', 'task', 'report', 'mixed'],
        default='mixed',
        help='Type of files to create (default: mixed)'
    )

    args = parser.parse_args()

    # Get script directory and inbox path
    script_dir = os.path.dirname(os.path.abspath(__file__))
    inbox_path = os.path.join(script_dir, 'Inbox')

    # Verify Inbox exists
    if not os.path.exists(inbox_path):
        print(f"ERROR: Inbox folder not found at {inbox_path}")
        print("Please run the initialize-vault skill first.")
        return 1

    print(f"Simulating Watcher script...")
    print(f"Creating {args.count} file(s) in: {inbox_path}\n")

    created_files = []

    if args.type == 'mixed':
        # Create a mix of different types
        types = ['notification', 'alert', 'task', 'report']
        for i in range(args.count):
            file_type = types[i % len(types)]
            filename = create_markdown_file(inbox_path, file_type, i + 1)
            created_files.append((filename, file_type))
    else:
        # Create files of specified type
        for i in range(args.count):
            filename = create_markdown_file(inbox_path, args.type, i + 1)
            created_files.append((filename, args.type))

    # Print summary
    print("=" * 60)
    print("FILES CREATED")
    print("=" * 60)
    for filename, file_type in created_files:
        priority = PRIORITIES.get(file_type, "medium")
        print(f"  ✓ {filename}")
        print(f"    Type: {file_type} | Priority: {priority}")

    print(f"\n[SUCCESS] Created {len(created_files)} file(s) in Inbox/")
    print("\nNext steps:")
    print("  1. Run the triage-inbox skill to process these files")
    print("  2. Run the update-dashboard skill to see updated metrics")

    return 0


if __name__ == '__main__':
    exit(main())
