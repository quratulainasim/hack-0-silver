# Multi-Agent Workflow System

**Version**: 2.0 (Silver Tier)
**Status**: ✅ Fully Operational
**Last Updated**: 2026-02-15

---

## 🎯 Overview

A comprehensive multi-agent workflow automation system that integrates Gmail, LinkedIn, and WhatsApp to streamline business communications and task management through intelligent automation and human-in-the-loop approval.

---

## 🏆 Tier System

### Bronze Tier (Foundation) ✅
**Status**: Complete - Foundation established

**Features:**
- Basic folder structure (Inbox, Needs_Action, Done)
- Manual file processing workflow
- Simple task tracking
- Basic metrics and reporting
- File-based state management

**Workflow:**
```
1. Create task file in Inbox/
2. Manually move to Needs_Action/
3. Manually create action plan
4. Manually execute task
5. Move to Done/
6. Manual metrics tracking
```

**Use Case**: Learning the system, understanding workflow concepts, manual task management

---

### Silver Tier (Current) ✅
**Status**: Operational - Full automation with HITL

**Features:**
- ✅ Gmail API integration (send emails)
- ✅ LinkedIn API integration (post updates)
- ✅ WhatsApp browser automation (capture messages)
- ✅ Automated strategic planning
- ✅ Human-in-the-loop approval workflow
- ✅ Automated execution via MCP servers
- ✅ Real-time dashboard metrics
- ✅ Comprehensive logging and archiving

**Workflow:**
```
1. Task arrives (manual or auto-captured from WhatsApp/LinkedIn)
   ↓
2. Strategic Planner creates action plan → Pending_Approval/
   ↓
3. Human reviews and approves → Approved/
   ↓
4. Executor runs via MCP APIs (Gmail/LinkedIn)
   ↓
5. Auto-archived to Done/ with logs and metrics
```

**Command**: `python scripts/workflow.py`

**Use Case**: Production automation, business communications, multi-channel engagement

---

## 📁 Project Structure

```
Silver-Tier/
├── .env                          # Environment variables (credentials)
├── .gitignore                    # Git ignore rules
├── requirements.txt              # Python dependencies
├── README.md                     # This file
├── Dashboard.md                  # Real-time metrics dashboard
├── Company_Handbook.md           # Business rules and guidelines
│
├── watchers/                     # Integration watchers
│   ├── linkedin_api_watcher.py   # LinkedIn API monitoring
│   ├── linkedin_simple_capture.py # LinkedIn browser automation
│   ├── whatsapp_simple_capture.py # WhatsApp browser automation
│   └── simulate_watcher.py       # Testing/simulation tool
│
├── setup/                        # Setup and configuration
│   ├── generate_gmail_token.py   # Gmail OAuth setup
│   └── linkedin_oauth_setup.py   # LinkedIn OAuth setup
│
├── scripts/                      # Core workflow scripts
│   ├── workflow.py               # Main workflow runner
│   ├── run_workflow.py           # Automated workflow runner
│   ├── complete_task.py          # Task completion helper
│   └── test_env_credentials.py   # Credential testing
│
├── config/                       # Configuration files
│   └── mcp.json                  # MCP server configuration
│
├── docs/                         # Documentation
│   ├── LINKEDIN_API_SETUP.md     # LinkedIn setup guide
│   ├── SETUP_WHATSAPP_LINKEDIN.md # Integration setup
│   ├── QUICK_START.md            # Quick start guide
│   ├── SYSTEM_SUMMARY.md         # System overview
│   └── linkedin_comment_message_guide.md
│
├── .claude/                      # Claude agents and skills
│   ├── agents/                   # Agent definitions
│   ├── skills/                   # Skill implementations
│   │   ├── gmail-ingest/
│   │   ├── linkedin-ingest/
│   │   ├── whatsapp-ingest/
│   │   ├── strategic-planner/
│   │   ├── approval-monitor/
│   │   ├── executor/
│   │   └── metric-auditor/
│   └── mcp_config.json           # MCP configuration
│
├── Inbox/                        # New incoming tasks
├── Needs_Action/                 # Tasks awaiting planning
├── Pending_Approval/             # Plans awaiting approval
├── Approved/                     # Approved plans ready for execution
├── Done/                         # Completed tasks (archived by date)
├── In_Progress/                  # Agent working folders
├── logs/                         # Execution logs
└── plans/                        # Strategic plans archive
```

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
playwright install chromium
```

### 2. Configure Credentials
Edit `.env` file with your API credentials:
```bash
# Gmail
GMAIL_CLIENT_ID=your-client-id
GMAIL_CLIENT_SECRET=your-client-secret
GMAIL_REFRESH_TOKEN=your-refresh-token

# LinkedIn
LINKEDIN_CLIENT_ID=your-client-id
LINKEDIN_CLIENT_SECRET=your-client-secret
LINKEDIN_ACCESS_TOKEN=your-access-token

# WhatsApp
WHATSAPP_PRIORITY_KEYWORDS=urgent,asap,invoice,payment,help,lead
```

### 3. Run Setup Scripts
```bash
# Setup Gmail OAuth
python setup/generate_gmail_token.py

# Setup LinkedIn OAuth
python setup/linkedin_oauth_setup.py
```

### 4. Test Integrations
```bash
# Test credentials loading
python scripts/test_env_credentials.py

# Test Gmail
python .claude/skills/executor/gmail_api.py "test@email.com" "Test" "Test message"

# Test WhatsApp capture
python watchers/whatsapp_simple_capture.py
```

### 5. Run Your First Workflow
```bash
# Create a task file
cat > Inbox/test_task.md << 'EOF'
---
source: manual
type: email
priority: high
---

# Test Email Task
Send test email to verify system is working.

**To**: your@email.com
**Subject**: System Test
**Body**: Testing the multi-agent workflow system.
EOF

# Run workflow
python scripts/workflow.py
```

---

## 🔄 Workflow Comparison

### Bronze Tier (Manual)
| Step | Action | Time |
|------|--------|------|
| 1 | Create task file | 2 min |
| 2 | Move to Needs_Action | 30 sec |
| 3 | Write action plan | 5 min |
| 4 | Execute manually | 3 min |
| 5 | Move to Done | 30 sec |
| **Total** | **~11 minutes per task** | |

### Silver Tier (Automated)
| Step | Action | Time |
|------|--------|------|
| 1 | Create task file (or auto-captured) | 1 min |
| 2 | Run `python scripts/workflow.py` | 30 sec |
| 3 | Review auto-generated plan | 1 min |
| 4 | System executes automatically | 10 sec |
| 5 | Auto-archived with logs | Instant |
| **Total** | **~2.5 minutes per task** | |

**Time Savings**: 77% reduction in processing time

---

## 📊 Integration Status

| Integration | Status | Method | Capabilities |
|------------|--------|--------|--------------|
| **Gmail** | ✅ Operational | API | Send emails, full automation |
| **LinkedIn** | ✅ Operational | API | Post updates, read profile |
| **WhatsApp** | ✅ Operational | Browser | Capture priority messages |
| **Workflow** | ✅ Operational | Automated | End-to-end automation |

---

## 🔑 Key Features

### Automated Integrations
- **Gmail API**: Send emails programmatically with OAuth authentication
- **LinkedIn API**: Post updates automatically with profile access
- **WhatsApp Browser**: Capture priority messages via Playwright automation

### Intelligent Workflow
- **Strategic Planning**: Auto-generate action plans based on task context
- **Human Approval**: Review and approve before execution (HITL)
- **Automated Execution**: Run approved plans via MCP servers
- **Comprehensive Logging**: Track all actions with timestamps and results

### Real-Time Dashboard
- Email count (last 2 days)
- LinkedIn posts (last 2 days)
- Resolved tasks (last 2 days)
- Success rate and metrics

---

## 📝 Usage Examples

### Send Email via Gmail
```bash
python .claude/skills/executor/gmail_api.py \
  "recipient@email.com" \
  "Subject Line" \
  "Email body text"
```

### Post to LinkedIn
```bash
python -c "
from dotenv import load_dotenv
import os, sys
from pathlib import Path
load_dotenv()
sys.path.insert(0, '.claude/skills/executor')
from linkedin_api import LinkedInAPI
api = LinkedInAPI(os.getenv('LINKEDIN_ACCESS_TOKEN'))
print(api.post_update('Your LinkedIn post text'))
"
```

### Capture WhatsApp Messages
```bash
python watchers/whatsapp_simple_capture.py
```

### Run Complete Workflow
```bash
python scripts/workflow.py
```

### Update Dashboard Metrics
```bash
python .claude/skills/metric-auditor/scripts/metric_auditor.py --days 2
```

---

## 🛠️ Configuration

### Environment Variables (.env)
All credentials are stored securely in `.env` file:
- Gmail OAuth credentials
- LinkedIn OAuth credentials
- WhatsApp configuration
- Workflow settings

### MCP Configuration (.claude/mcp_config.json)
Contains server configurations for:
- Gmail MCP server
- LinkedIn MCP server
- Browser automation settings

---

## 📈 Metrics & Reporting

### Dashboard Metrics
View real-time metrics in `Dashboard.md`:
- Emails sent (last 2 days)
- LinkedIn posts (last 2 days)
- Tasks resolved (last 2 days)
- Success rate

### Update Dashboard
```bash
python .claude/skills/metric-auditor/scripts/metric_auditor.py --days 2
```

### Logs
All execution logs are stored in `logs/` folder with timestamps.

### Plans Archive
All strategic plans are archived in `plans/` folder for reference.

---

## 🔒 Security

- ✅ Credentials stored in `.env` (gitignored)
- ✅ OAuth tokens for API access
- ✅ Session-based authentication for WhatsApp
- ✅ No hardcoded credentials in code
- ✅ Secure token refresh mechanisms
- ✅ MCP server authentication

---

## 🐛 Troubleshooting

### LinkedIn Token Expired
```bash
python setup/linkedin_oauth_setup.py
```

### WhatsApp Session Lost
```bash
python watchers/whatsapp_simple_capture.py
# Scan QR code again
```

### Gmail Authentication Failed
```bash
# Check .env file
cat .env | grep GMAIL

# Re-run OAuth setup
python setup/generate_gmail_token.py
```

### Workflow Not Processing Files
```bash
# Check folder contents
ls Inbox/ Needs_Action/ Pending_Approval/ Approved/

# Run workflow manually
python scripts/workflow.py
```

---

## 📚 Documentation

- **Quick Start**: `docs/QUICK_START.md`
- **LinkedIn Setup**: `docs/LINKEDIN_API_SETUP.md`
- **Integration Guide**: `docs/SETUP_WHATSAPP_LINKEDIN.md`
- **System Summary**: `docs/SYSTEM_SUMMARY.md`
- **LinkedIn Features**: `docs/linkedin_comment_message_guide.md`

---

## 🎯 Roadmap

### ✅ Completed (Silver Tier)
- Gmail API integration
- LinkedIn API integration
- WhatsApp browser automation
- Automated workflow
- Strategic planning
- Approval workflow
- Dashboard metrics
- Comprehensive logging

### 🔄 Future (Gold Tier)
- Advanced AI-powered planning
- Multi-user support
- Advanced analytics and reporting
- Mobile app integration
- Slack/Teams integration
- Webhook support
- API rate limiting and queuing

---

## 📄 License

Proprietary - Internal Use Only

---

## 👥 Support

For issues or questions:
1. Check documentation in `docs/`
2. Review logs in `logs/`
3. Test credentials: `python scripts/test_env_credentials.py`
4. Check Dashboard: `Dashboard.md`

---

## ✅ System Status

**Current Tier**: Silver
**Operational Status**: ✅ Fully Functional
**Integrations**: 3/3 Working (Gmail, LinkedIn, WhatsApp)
**Automation Level**: High
**Time Savings**: 77% vs Bronze Tier

**Ready for production use!**

---

*Built with Claude Code - Multi-Agent Workflow System*
