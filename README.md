# IT Service Desk Triage Assistant

Automatically classifies IT support tickets by **category** and **priority**, then produces structured JSON output with an executive summary, recommended next actions, and clarifying questions.

## Features

- **Rule-based classification** — fast, zero-dependency keyword scoring that works offline
- **AI-powered classification** — optional mode using the Anthropic API (Claude) for higher accuracy on ambiguous tickets
- **Structured JSON output** — consistent schema for integration with ITSM tools, dashboards, or automation pipelines
- **13 standard categories** covering common IT service desk request types
- **4-tier priority model** (P1–P4) aligned with ITIL best practices

## Quick start

```bash
# Rule-based classification (default)
python -m triage.cli -t "I can't log in to my account, password needs reset" --pretty

# Read ticket from a file
python -m triage.cli -f ticket.txt --pretty

# Read from stdin
echo "VPN keeps disconnecting" | python -m triage.cli --pretty

# AI-powered classification (requires ANTHROPIC_API_KEY)
export ANTHROPIC_API_KEY="sk-..."
python -m triage.cli -t "My laptop won't turn on" --mode ai --pretty
```

## Output format

```json
{
  "category": "Access & Identity (SSO/MFA/password/permissions)",
  "priority": "P2",
  "reasoning_short": "Classified as 'Access & Identity' at P2 based on keyword analysis.",
  "executive_summary": [
    "A user is blocked from completing their core work.",
    "This ticket relates to Access & Identity (SSO/MFA/password/permissions)."
  ],
  "next_actions": [
    "Acknowledge the ticket and set expectations with the requester.",
    "Verify the user's identity through standard verification procedures.",
    "Check the identity provider (Okta/Azure AD) for account status.",
    "Reset credentials or unlock the account if verified.",
    "Document findings and update the ticket."
  ],
  "questions_to_ask": [
    "Are there any error messages or codes displayed?",
    "When did this issue first occur?"
  ]
}
```

## Categories

| Category | Examples |
|---|---|
| Access & Identity | SSO, MFA, password reset, permissions |
| Device | Laptop, desktop, peripherals |
| macOS Support | macOS-specific issues |
| Windows Support | Windows-specific issues |
| Mobile | iOS, Android devices |
| Network & Connectivity | VPN, Wi-Fi, DNS |
| Microsoft 365 | Outlook, Teams, SharePoint, OneDrive |
| Collaboration & AV | Zoom, Meet, conference rooms |
| Applications | Line-of-business apps |
| Security Incident | Phishing, malware, suspicious activity |
| Hardware Procurement | New equipment, asset management |
| Onboarding / Offboarding | New hire setup, departing employee |
| Other / Unclear | Needs more information |

## Priority levels

| Priority | Criteria |
|---|---|
| **P1** (Critical) | Widespread outage, security incident, VIP blocked, revenue impact |
| **P2** (High) | User blocked from core work, multiple users impacted, deadline today |
| **P3** (Medium) | Workaround exists, non-urgent single-user issue |
| **P4** (Low) | How-to questions, minor issues, informational |

## Running tests

```bash
python -m pytest tests/ -v
```

## Project structure

```
itservices/
├── triage/
│   ├── __init__.py        # Package init
│   ├── categories.py      # Allowed categories and keyword mappings
│   ├── engine.py          # Core triage logic (rules + AI)
│   └── cli.py             # Command-line interface
├── tests/
│   └── test_engine.py     # Test suite
├── examples/
│   └── tickets.json       # Sample tickets for testing
├── requirements.txt       # Python dependencies
└── README.md
```

## Requirements

- Python 3.9+
- `anthropic` package (only for AI mode)
