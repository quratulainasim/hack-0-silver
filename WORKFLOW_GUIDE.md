# Complete Workflow Guide - Step by Step

**Multi-Agent Workflow System - Silver Tier**
**Date**: 2026-02-15

---

## Prerequisites Check

Before starting, verify your credentials are configured:

```bash
# Test all credentials
python scripts/test_env_credentials.py
```

You should see:
- ✅ Gmail credentials loaded
- ✅ LinkedIn credentials loaded
- ✅ WhatsApp keywords configured

---

## STEP 1: Capture Incoming Messages

### Option A: Capture WhatsApp Messages

```bash
# Run WhatsApp capture (opens browser)
python watchers/whatsapp_simple_capture.py
```

**What happens:**
1. Browser opens to WhatsApp Web
2. Scan QR code with your phone (first time only)
3. Script monitors for priority keywords: urgent, asap, invoice, payment, help, lead, meeting, deadline, important, critical, client
4. When priority message detected, creates file in /Inbox
5. Press Ctrl+C to stop monitoring

**Output:**
- Creates: `Inbox/WA_YYYY-MM-DD_HHMMSS_sender-name.md`

---

### Option B: Capture LinkedIn Notifications

```bash
# Run LinkedIn capture (opens browser)
python watchers/linkedin_simple_capture.py
```

**What happens:**
1. Browser opens to LinkedIn
2. Login if needed (session persists)
3. Script captures notifications (comments, messages, connection requests)
4. Creates files in /Inbox for each notification
5. Press Ctrl+C to stop monitoring

**Output:**
- Creates: `Inbox/LI_YYYY-MM-DD_HHMMSS_notification-type.md`

---

### Option C: Manual Task Creation

Create a task file manually in /Inbox:

**Example 1: Send Email**
```bash
cat > Inbox/send_welcome_email.md << 'EOF'
---
source: manual
type: email
priority: high
---

# Send Welcome Email to New Client

Send welcome email to new client who just signed up.

**To**: newclient@example.com
**Subject**: Welcome to Our Service!
**Body**:
Thank you for joining us! We're excited to have you on board.

Here's what you can expect:
- Dedicated support team
- 24/7 access to our platform
- Regular updates and improvements

If you have any questions, feel free to reach out.

Best regards,
Your Team
EOF
```

**Example 2: Post to LinkedIn**
```bash
cat > Inbox/linkedin_announcement.md << 'EOF'
---
source: manual
type: linkedin_post
priority: high
---

# LinkedIn Post - Product Launch

Announce our new product launch to LinkedIn network.

## Post Content

🚀 Exciting news! We're launching our new product today!

Key features:
✅ Feature 1 - Description
✅ Feature 2 - Description
✅ Feature 3 - Description

Learn more at our website.

#ProductLaunch #Innovation #Technology
EOF
```

---

## STEP 2: Run the Complete Workflow

```bash
# Run the automated workflow
python scripts/workflow.py
```

**What happens:**

**Phase 1: Triage (Inbox → Needs_Action)**
- Scans /Inbox folder
- Moves all .md files to /Needs_Action
- Updates file metadata

**Phase 2: Strategic Planning (Needs_Action → Pending_Approval)**
- For each item in /Needs_Action:
  - Analyzes the task
  - Creates strategic Plan.md
  - Determines required MCP tool (Gmail or LinkedIn)
  - Generates draft content
  - Moves to /Pending_Approval

**Phase 3: Auto-Approval (Pending_Approval → Approved)**
- Reviews plans in /Pending_Approval
- Moves to /Approved (in production, human reviews here)

**Phase 4: Execution (Approved → Done)**
- For each item in /Approved:
  - Reads Plan.md
  - Executes via Gmail MCP or LinkedIn MCP
  - Creates execution summary
  - Archives to /Done/YYYY-MM-DD/

**Output:**
```
=== WORKFLOW START ===

[1] Inbox -> Needs_Action
    OK send_welcome_email.md
    OK linkedin_announcement.md

[2] Creating Plans...
    OK 2026-02-15_send-welcome-email
    OK 2026-02-15_linkedin-announcement

[3] Pending_Approval -> Approved
    OK 2026-02-15_send-welcome-email
    OK 2026-02-15_linkedin-announcement

[4] Executing Approved Items...
    OK Email sent - Message ID: <abc123@gmail.com>
    OK LinkedIn post published - Post ID: urn:li:share:123456

=== WORKFLOW COMPLETE ===
```

---

## STEP 3: Review Execution Results

### Check Dashboard
```bash
# Update and view dashboard
python scripts/update_dashboard.py
cat Dashboard.md
```

**Dashboard shows:**
- Items requiring action: 0
- Workload status: [OK All clear]
- Recently completed: 2 items
- All integrations: Operational

### Check Completed Items
```bash
# View today's completed items
ls -la Done/$(date +%Y-%m-%d)/
```

**Each completed item folder contains:**
- `Plan.md` - Strategic plan that was executed
- `original_file.md` - Original task file
- `EXECUTION_SUMMARY.md` - Execution results and confirmation

### View Execution Summary
```bash
# View execution summary for a specific item
cat Done/2026-02-15/2026-02-15_send-welcome-email/EXECUTION_SUMMARY.md
```

---

## STEP 4: Manual Execution (Optional)

If you want to execute items manually without the full workflow:

### Execute Approved Items Only
```bash
# Execute all items in /Approved folder
python scripts/executor.py
```

### Send Email Directly
```bash
# Send email via Gmail API
python .claude/skills/executor/gmail_api.py \
  "recipient@example.com" \
  "Email Subject" \
  "Email body text here"
```

### Post to LinkedIn Directly
```bash
# Post to LinkedIn via API
python -c "
from dotenv import load_dotenv
import os, sys
sys.path.insert(0, '.claude/skills/executor')
from linkedin_api import LinkedInAPI
load_dotenv()
api = LinkedInAPI(os.getenv('LINKEDIN_ACCESS_TOKEN'))
result = api.post_update('Your LinkedIn post text here')
print(result)
"
```

---

## Complete Example Workflow

### Scenario: Respond to Urgent WhatsApp Message

**Step 1: Capture WhatsApp Message**
```bash
python watchers/whatsapp_simple_capture.py
```
- WhatsApp message arrives: "URGENT: Need invoice for last month"
- Script detects "urgent" and "invoice" keywords
- Creates: `Inbox/WA_2026-02-15_143022_client-name.md`

**Step 2: Run Workflow**
```bash
python scripts/workflow.py
```
- Moves to Needs_Action
- Creates plan: "Send invoice via email"
- Determines: Use Gmail MCP
- Generates draft email with invoice details
- Executes: Sends email via Gmail
- Archives to Done/

**Step 3: Verify**
```bash
python scripts/update_dashboard.py
cat Dashboard.md
```
- Dashboard shows: 1 item completed
- Type: whatsapp → email response
- Status: Success

---

## Monitoring & Maintenance

### Daily Monitoring
```bash
# Check dashboard status
python scripts/update_dashboard.py && cat Dashboard.md

# Check for items requiring action
ls Needs_Action/

# Check for pending approvals
ls Pending_Approval/

# Check for approved items ready to execute
ls Approved/
```

### Continuous Monitoring (Background)
```bash
# Run WhatsApp capture in background
nohup python watchers/whatsapp_simple_capture.py > logs/whatsapp.log 2>&1 &

# Run LinkedIn capture in background
nohup python watchers/linkedin_simple_capture.py > logs/linkedin.log 2>&1 &

# Check logs
tail -f logs/whatsapp.log
tail -f logs/linkedin.log
```

---

## Workflow Folder Structure

```
Silver-Tier/
├── Inbox/                    # New incoming tasks
│   ├── WA_*.md              # WhatsApp captures
│   ├── LI_*.md              # LinkedIn captures
│   └── manual_*.md          # Manual tasks
│
├── Needs_Action/            # Awaiting planning
│   └── (empty after workflow runs)
│
├── Pending_Approval/        # Plans awaiting review
│   └── YYYY-MM-DD_task-name/
│       ├── Plan.md          # Strategic plan
│       └── original.md      # Original task
│
├── Approved/                # Ready for execution
│   └── YYYY-MM-DD_task-name/
│       ├── Plan.md
│       └── original.md
│
└── Done/                    # Completed & archived
    └── YYYY-MM-DD/
        └── YYYY-MM-DD_task-name/
            ├── Plan.md
            ├── original.md
            └── EXECUTION_SUMMARY.md
```

---

## Troubleshooting

### WhatsApp Session Lost
```bash
# Re-authenticate WhatsApp
python watchers/whatsapp_simple_capture.py
# Scan QR code again
```

### LinkedIn Token Expired
```bash
# Regenerate LinkedIn token
python setup/linkedin_oauth_setup.py
# Follow OAuth flow in browser
```

### Gmail Authentication Failed
```bash
# Regenerate Gmail token
python setup/generate_gmail_token.py
# Follow OAuth flow in browser
```

### Workflow Not Processing
```bash
# Check folder contents
ls Inbox/ Needs_Action/ Pending_Approval/ Approved/

# Run workflow manually
python scripts/workflow.py

# Check for errors
cat logs/*.log
```

### Execution Failed
```bash
# Check error reports
find Approved/ -name "ERROR.md" -exec cat {} \;

# Retry execution
python scripts/executor.py
```

---

## Quick Reference Commands

```bash
# Capture WhatsApp messages
python watchers/whatsapp_simple_capture.py

# Capture LinkedIn notifications
python watchers/linkedin_simple_capture.py

# Run complete workflow
python scripts/workflow.py

# Execute approved items only
python scripts/executor.py

# Update dashboard
python scripts/update_dashboard.py

# View dashboard
cat Dashboard.md

# Test credentials
python scripts/test_env_credentials.py

# Send email directly
python .claude/skills/executor/gmail_api.py "to@email.com" "Subject" "Body"

# Check completed items
ls Done/$(date +%Y-%m-%d)/
```

---

## Best Practices

1. **Run watchers periodically** - Capture messages every 15-30 minutes
2. **Review Pending_Approval** - Check plans before execution (safety)
3. **Monitor Dashboard daily** - Track workload and completions
4. **Archive old Done items** - Move to backup after 30 days
5. **Rotate LinkedIn token** - Refresh every 59 days
6. **Test integrations weekly** - Verify Gmail/LinkedIn still working

---

## Production Workflow

For production use, set up scheduled tasks:

**Windows (Task Scheduler):**
```
# Every 15 minutes: Capture WhatsApp
python D:\Hackathon-0\Silver-Tier\watchers\whatsapp_simple_capture.py

# Every 30 minutes: Run workflow
python D:\Hackathon-0\Silver-Tier\scripts\workflow.py

# Every hour: Update dashboard
python D:\Hackathon-0\Silver-Tier\scripts\update_dashboard.py
```

**Linux/Mac (cron):**
```bash
# Edit crontab
crontab -e

# Add these lines:
*/15 * * * * cd /path/to/Silver-Tier && python watchers/whatsapp_simple_capture.py
*/30 * * * * cd /path/to/Silver-Tier && python scripts/workflow.py
0 * * * * cd /path/to/Silver-Tier && python scripts/update_dashboard.py
```

---

**Your Multi-Agent Workflow System is ready for production use!**

*Complete Workflow Guide - Silver Tier*
*Last Updated: 2026-02-15*
