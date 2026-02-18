#!/usr/bin/env python3
"""
MCP Connectivity Test Script

Tests connectivity to all MCP servers and logs results to Dashboard.
"""

import sys
from pathlib import Path
from datetime import datetime
import subprocess
import json


def test_gmail_mcp() -> dict:
    """Test Gmail MCP connectivity."""
    try:
        result = subprocess.run(
            ['npx', '-y', '@modelcontextprotocol/server-gmail', '--version'],
            capture_output=True,
            timeout=10,
            text=True
        )
        return {
            'connected': result.returncode == 0,
            'output': result.stdout.strip() if result.returncode == 0 else result.stderr.strip(),
            'error': None if result.returncode == 0 else result.stderr.strip()
        }
    except subprocess.TimeoutExpired:
        return {'connected': False, 'output': '', 'error': 'Timeout'}
    except FileNotFoundError:
        return {'connected': False, 'output': '', 'error': 'npx not found - install Node.js'}
    except Exception as e:
        return {'connected': False, 'output': '', 'error': str(e)}


def test_browser_mcp() -> dict:
    """Test Browser MCP connectivity."""
    try:
        result = subprocess.run(
            ['npx', '-y', 'playwright-mcp', '--version'],
            capture_output=True,
            timeout=10,
            text=True
        )
        return {
            'connected': result.returncode == 0,
            'output': result.stdout.strip() if result.returncode == 0 else result.stderr.strip(),
            'error': None if result.returncode == 0 else result.stderr.strip()
        }
    except subprocess.TimeoutExpired:
        return {'connected': False, 'output': '', 'error': 'Timeout'}
    except FileNotFoundError:
        return {'connected': False, 'output': '', 'error': 'npx not found - install Node.js'}
    except Exception as e:
        return {'connected': False, 'output': '', 'error': str(e)}


def check_mcp_config() -> dict:
    """Check if MCP configuration file exists and is valid."""
    config_path = Path('.claude/mcp_config.json')

    if not config_path.exists():
        return {
            'valid': False,
            'error': 'mcp_config.json not found',
            'path': str(config_path.absolute())
        }

    try:
        with open(config_path, 'r') as f:
            config = json.load(f)

        # Check for required servers
        servers = config.get('mcpServers', {})
        has_gmail = 'gmail' in servers
        has_browser = 'browser' in servers

        # Check for placeholder credentials
        gmail_config = servers.get('gmail', {}).get('env', {})
        has_real_credentials = not any(
            'YOUR_' in str(v) or 'HERE' in str(v)
            for v in gmail_config.values()
        )

        return {
            'valid': True,
            'has_gmail': has_gmail,
            'has_browser': has_browser,
            'has_real_credentials': has_real_credentials,
            'path': str(config_path.absolute())
        }
    except json.JSONDecodeError as e:
        return {
            'valid': False,
            'error': f'Invalid JSON: {e}',
            'path': str(config_path.absolute())
        }
    except Exception as e:
        return {
            'valid': False,
            'error': str(e),
            'path': str(config_path.absolute())
        }


def log_heartbeat(vault_path: Path, results: dict):
    """Log heartbeat results to Dashboard."""
    dashboard_path = vault_path / 'Dashboard.md'
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    # Determine overall status
    all_connected = results['gmail']['connected'] and results['browser']['connected']
    config_valid = results['config']['valid']

    if all_connected and config_valid:
        overall_status = '✅ All Systems Operational'
        status_icon = '🟢'
    elif config_valid and (results['gmail']['connected'] or results['browser']['connected']):
        overall_status = '⚠️ Partial Connectivity'
        status_icon = '🟡'
    else:
        overall_status = '🔴 Systems Down'
        status_icon = '🔴'

    # Create heartbeat section
    heartbeat = f"""

---

## {status_icon} MCP Connectivity Heartbeat

**Last Check**: {timestamp}
**Overall Status**: {overall_status}

### MCP Servers

| Server | Status | Details |
|--------|--------|---------|
| Gmail MCP | {'🟢 Connected' if results['gmail']['connected'] else '🔴 Disconnected'} | {results['gmail']['output'] or results['gmail']['error']} |
| Browser MCP | {'🟢 Connected' if results['browser']['connected'] else '🔴 Disconnected'} | {results['browser']['output'] or results['browser']['error']} |

### Configuration

| Check | Status | Details |
|-------|--------|---------|
| Config File | {'✅ Valid' if results['config']['valid'] else '❌ Invalid'} | {results['config'].get('path', 'N/A')} |
| Gmail Server | {'✅ Configured' if results['config'].get('has_gmail') else '❌ Missing'} | {'Credentials set' if results['config'].get('has_real_credentials') else 'Using placeholders'} |
| Browser Server | {'✅ Configured' if results['config'].get('has_browser') else '❌ Missing'} | Browser automation ready |

### Next Steps

"""

    # Add recommendations based on status
    if not results['config']['valid']:
        heartbeat += "- ⚠️ Fix MCP configuration file\n"
    if not results['config'].get('has_real_credentials', False):
        heartbeat += "- ⚠️ Update Gmail credentials in mcp_config.json\n"
    if not results['gmail']['connected']:
        heartbeat += "- ⚠️ Install Gmail MCP: `npm install -g @modelcontextprotocol/server-gmail`\n"
    if not results['browser']['connected']:
        heartbeat += "- ⚠️ Install Browser MCP: `npm install -g playwright-mcp`\n"
    if all_connected and config_valid and results['config'].get('has_real_credentials'):
        heartbeat += "- ✅ System ready for execution\n"
        heartbeat += "- ✅ Run test execution to verify end-to-end workflow\n"

    heartbeat += "\n---\n"

    # Append to dashboard
    try:
        with open(dashboard_path, 'a', encoding='utf-8') as f:
            f.write(heartbeat)
        print(f"[OK] Heartbeat logged to {dashboard_path}")
    except Exception as e:
        print(f"[ERROR] Failed to log to Dashboard: {e}")

    return heartbeat


def main():
    """Main heartbeat test."""
    vault_path = Path.cwd()

    print("=" * 70)
    print("MCP Connectivity Heartbeat Test")
    print("=" * 70)
    print()

    # Check MCP configuration
    print("[INFO] Checking MCP configuration...")
    config_result = check_mcp_config()

    if config_result['valid']:
        print(f"  [OK] Config file found: {config_result['path']}")
        print(f"  [INFO] Gmail server: {'YES' if config_result['has_gmail'] else 'NO'}")
        print(f"  [INFO] Browser server: {'YES' if config_result['has_browser'] else 'NO'}")
        print(f"  [INFO] Real credentials: {'YES' if config_result.get('has_real_credentials') else 'NO (using placeholders)'}")
    else:
        print(f"  [ERROR] {config_result['error']}")
    print()

    # Test Gmail MCP
    print("[INFO] Testing Gmail MCP connectivity...")
    gmail_result = test_gmail_mcp()

    if gmail_result['connected']:
        print(f"  [OK] Gmail MCP connected: {gmail_result['output']}")
    else:
        print(f"  [ERROR] Gmail MCP disconnected: {gmail_result['error']}")
    print()

    # Test Browser MCP
    print("[INFO] Testing Browser MCP connectivity...")
    browser_result = test_browser_mcp()

    if browser_result['connected']:
        print(f"  [OK] Browser MCP connected: {browser_result['output']}")
    else:
        print(f"  [ERROR] Browser MCP disconnected: {browser_result['error']}")
    print()

    # Compile results
    results = {
        'config': config_result,
        'gmail': gmail_result,
        'browser': browser_result
    }

    # Log to Dashboard
    print("[INFO] Logging heartbeat to Dashboard.md...")
    heartbeat_output = log_heartbeat(vault_path, results)
    print(heartbeat_output)

    # Summary
    print("=" * 70)
    print("Summary")
    print("=" * 70)

    all_ok = (
        config_result['valid'] and
        config_result.get('has_real_credentials', False) and
        gmail_result['connected'] and
        browser_result['connected']
    )

    if all_ok:
        print("[SUCCESS] All MCP servers connected and configured!")
        print("[INFO] System ready for execution")
        sys.exit(0)
    else:
        print("[WARNING] Some issues detected - see details above")
        print("[INFO] Review Dashboard.md for recommendations")
        sys.exit(1)


if __name__ == "__main__":
    main()
