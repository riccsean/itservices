"""Core triage engine — rule-based and AI-powered classification."""

from __future__ import annotations

import json
import re
from typing import Any

from triage.categories import ALLOWED_CATEGORIES, CATEGORY_KEYWORDS

# ---------------------------------------------------------------------------
# Priority indicators
# ---------------------------------------------------------------------------

P1_INDICATORS = [
    "outage", "all users", "company-wide", "everyone affected",
    "entire office", "security breach", "ransomware", "data breach",
    "ceo", "cfo", "cto", "coo", "vp ", "vice president", "executive",
    "c-suite", "revenue", "production down", "site down", "service down",
    "widespread", "critical system", "all employees",
]

P2_INDICATORS = [
    "blocked", "cannot work", "can't work", "unable to work",
    "deadline today", "urgent", "asap", "immediately", "multiple users",
    "several people", "team affected", "department",
]

P3_INDICATORS = [
    "workaround", "intermittent", "sometimes", "minor",
    "when i try", "occasionally", "not urgent",
]

P4_INDICATORS = [
    "how to", "how do i", "question", "wondering", "just wanted to know",
    "is it possible", "can i", "nice to have", "low priority",
    "informational", "fyi",
]


# ---------------------------------------------------------------------------
# Rule-based classifier
# ---------------------------------------------------------------------------

def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower().strip())


def _keyword_match(keyword: str, text: str) -> bool:
    """Check for whole-word keyword match using word boundaries."""
    pattern = r"\b" + re.escape(keyword) + r"\b"
    return bool(re.search(pattern, text))


def classify_category(ticket_text: str) -> str:
    """Return the best-matching category using keyword scoring."""
    text = _normalize(ticket_text)
    scores: dict[str, float] = {}

    for category, keywords, weight in CATEGORY_KEYWORDS:
        score = sum(weight for kw in keywords if _keyword_match(kw, text))
        if score > 0:
            scores[category] = scores.get(category, 0) + score

    if not scores:
        return "Other / Unclear"

    return max(scores, key=scores.get)


def classify_priority(ticket_text: str) -> str:
    """Return a priority level (P1–P4) using keyword heuristics."""
    text = _normalize(ticket_text)

    if any(ind in text for ind in P1_INDICATORS):
        return "P1"
    if any(ind in text for ind in P2_INDICATORS):
        return "P2"
    if any(ind in text for ind in P4_INDICATORS):
        return "P4"
    if any(ind in text for ind in P3_INDICATORS):
        return "P3"

    # Default: single-user, non-urgent → P3
    return "P3"


def build_executive_summary(ticket_text: str, category: str, priority: str) -> list[str]:
    """Generate a simple executive summary (rule-based fallback)."""
    bullets: list[str] = []
    text = _normalize(ticket_text)

    # Impact bullet
    if priority == "P1":
        bullets.append("A critical issue is affecting multiple users or a key business service.")
    elif priority == "P2":
        bullets.append("A user is blocked from completing their core work.")
    elif priority == "P3":
        bullets.append("A non-urgent issue has been reported that may have a workaround.")
    else:
        bullets.append("An informational or low-impact request has been submitted.")

    # Category bullet
    bullets.append(f"This ticket relates to {category}.")

    # Urgency bullet
    if "deadline" in text or "urgent" in text or "asap" in text:
        bullets.append("The requester indicated time sensitivity.")

    return bullets


def build_next_actions(category: str, priority: str) -> list[str]:
    """Suggest ordered next actions based on category and priority."""
    actions: list[str] = []

    if priority == "P1":
        actions.append("Acknowledge the ticket immediately and notify the on-call team.")
    else:
        actions.append("Acknowledge the ticket and set expectations with the requester.")

    # Category-specific actions
    cat_actions = {
        "Access & Identity (SSO/MFA/password/permissions)": [
            "Verify the user's identity through standard verification procedures.",
            "Check the identity provider (Okta/Azure AD) for account status and recent auth events.",
            "Reset credentials or unlock the account if verified.",
        ],
        "Device (Laptop/Desktop/Peripherals)": [
            "Gather device make/model and serial number.",
            "Attempt remote diagnostics or schedule an in-person assessment.",
            "Arrange a loaner device if the user is blocked.",
        ],
        "macOS Support": [
            "Confirm macOS version and device model.",
            "Check MDM status and recent software updates.",
            "Attempt remote troubleshooting via screen-sharing.",
        ],
        "Windows Support": [
            "Confirm Windows version and device model.",
            "Check for pending Windows updates or recent changes.",
            "Attempt remote troubleshooting via screen-sharing.",
        ],
        "Mobile (iOS/Android)": [
            "Confirm device model, OS version, and MDM enrollment status.",
            "Attempt remote troubleshooting or push a configuration profile.",
        ],
        "Network & Connectivity (VPN/Wi-Fi/DNS)": [
            "Confirm the user's location and network they are connected to.",
            "Check VPN/network service health dashboards.",
            "Attempt connection reset or provide alternate connection instructions.",
        ],
        "Microsoft 365 (Outlook/Teams/SharePoint/OneDrive)": [
            "Check Microsoft 365 service health dashboard for active incidents.",
            "Verify the user's license assignment and mailbox status.",
            "Clear local cache or reset the affected application.",
        ],
        "Collaboration & AV (Zoom/Meet/Rooms/Headsets)": [
            "Confirm the meeting platform, room/device involved.",
            "Check for known service outages on the platform status page.",
            "Test audio/video hardware and update drivers or firmware.",
        ],
        "Applications (Line-of-business apps)": [
            "Identify the exact application name and version.",
            "Check application logs and recent deployment changes.",
            "Engage the application owner or vendor support if needed.",
        ],
        "Security Incident / Suspicious Activity": [
            "Isolate the affected device/account immediately.",
            "Escalate to the Security Operations team.",
            "Preserve logs and evidence for investigation.",
            "Notify the user not to interact further with the suspicious content.",
        ],
        "Hardware Procurement / Asset Management": [
            "Confirm the request details (item, specs, justification).",
            "Check inventory for available stock.",
            "Submit a procurement request through the standard approval workflow.",
        ],
        "Onboarding / Offboarding": [
            "Confirm the employee's start/end date and department.",
            "Trigger the onboarding/offboarding checklist in the ITSM tool.",
            "Coordinate with HR and the employee's manager.",
        ],
    }

    actions.extend(cat_actions.get(category, [
        "Gather additional details from the requester.",
        "Research the issue and identify the appropriate support team.",
    ]))

    actions.append("Document findings and update the ticket.")
    return actions


def build_questions(ticket_text: str, category: str) -> list[str]:
    """Identify missing information and generate clarifying questions."""
    text = _normalize(ticket_text)
    questions: list[str] = []

    # Generic checks
    if not any(w in text for w in ["laptop", "desktop", "macbook", "iphone", "ipad", "android", "phone", "pc", "imac"]):
        if category in [
            "Device (Laptop/Desktop/Peripherals)",
            "macOS Support",
            "Windows Support",
            "Mobile (iOS/Android)",
        ]:
            questions.append("What device make and model are you using?")

    if not any(w in text for w in ["windows", "macos", "mac os", "ios", "android", "linux"]):
        if category in ["Device (Laptop/Desktop/Peripherals)", "macOS Support", "Windows Support"]:
            questions.append("Which operating system and version is installed?")

    if not any(w in text for w in ["error", "message", "screenshot", "code"]):
        questions.append("Are there any error messages or codes displayed? If so, please share a screenshot.")

    if not any(w in text for w in ["started", "since", "began", "when", "today", "yesterday", "ago"]):
        questions.append("When did this issue first occur?")

    if not any(w in text for w in ["tried", "restarted", "rebooted", "cleared", "reinstalled"]):
        questions.append("Have you tried any troubleshooting steps already (e.g., restarting the device or application)?")

    return questions


def triage_ticket_rules(ticket_text: str) -> dict[str, Any]:
    """Classify a ticket using rule-based heuristics (no API needed)."""
    category = classify_category(ticket_text)
    priority = classify_priority(ticket_text)
    summary = build_executive_summary(ticket_text, category, priority)
    actions = build_next_actions(category, priority)
    questions = build_questions(ticket_text, category)

    reasoning = (
        f"Classified as '{category}' at {priority} based on keyword analysis of the ticket text."
    )

    return {
        "category": category,
        "priority": priority,
        "reasoning_short": reasoning,
        "executive_summary": summary,
        "next_actions": actions,
        "questions_to_ask": questions,
    }


# ---------------------------------------------------------------------------
# AI-powered classifier (uses Anthropic API)
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """\
You are an IT Service Desk Triage Assistant.

TASK
Given the ticket text, produce:
1) Category (choose ONLY from the allowed categories below)
2) Priority (P1/P2/P3/P4) using the rules below
3) Executive summary (2-4 bullet points, non-technical, impact-first)
4) Next actions (3-6 bullets, ordered)
5) Questions to ask (if key information is missing)

ALLOWED CATEGORIES
- Access & Identity (SSO/MFA/password/permissions)
- Device (Laptop/Desktop/Peripherals)
- macOS Support
- Windows Support
- Mobile (iOS/Android)
- Network & Connectivity (VPN/Wi-Fi/DNS)
- Microsoft 365 (Outlook/Teams/SharePoint/OneDrive)
- Collaboration & AV (Zoom/Meet/Rooms/Headsets)
- Applications (Line-of-business apps)
- Security Incident / Suspicious Activity
- Hardware Procurement / Asset Management
- Onboarding / Offboarding
- Other / Unclear

PRIORITY RULES
- P1 (Critical): widespread outage OR likely security incident OR executive/VIP blocked OR revenue-critical service down
- P2 (High): single user blocked from core work OR multiple users impacted OR deadline today
- P3 (Medium): workaround exists OR non-urgent single-user issue
- P4 (Low): how-to request, minor issue, informational

OUTPUT FORMAT (MUST BE VALID JSON ONLY — no markdown fences, no extra text)
{
  "category": "...",
  "priority": "P1|P2|P3|P4",
  "reasoning_short": "One sentence explaining the classification decision.",
  "executive_summary": ["...", "..."],
  "next_actions": ["...", "..."],
  "questions_to_ask": ["...", "..."]
}

STYLE
- Be concise.
- Executive summary must focus on business impact.
- Do not include technical jargon in executive summary.
- If unclear, choose "Other / Unclear" and ask clarifying questions.
"""


def triage_ticket_ai(ticket_text: str, model: str = "claude-sonnet-4-5-20250929") -> dict[str, Any]:
    """Classify a ticket using the Anthropic API.

    Requires the ANTHROPIC_API_KEY environment variable to be set.
    Falls back to rule-based classification on failure.
    """
    try:
        import anthropic
    except ImportError:
        print("Warning: anthropic package not installed. Falling back to rule-based classification.")
        return triage_ticket_rules(ticket_text)

    import os

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("Warning: ANTHROPIC_API_KEY not set. Falling back to rule-based classification.")
        return triage_ticket_rules(ticket_text)

    try:
        client = anthropic.Anthropic(api_key=api_key)
        message = client.messages.create(
            model=model,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": f"TICKET TEXT:\n{ticket_text}"}],
        )

        raw = message.content[0].text.strip()
        # Strip markdown code fences if present.
        if raw.startswith("```"):
            raw = re.sub(r"^```(?:json)?\s*", "", raw)
            raw = re.sub(r"\s*```$", "", raw)

        result = json.loads(raw)

        # Validate the category.
        if result.get("category") not in ALLOWED_CATEGORIES:
            result["category"] = "Other / Unclear"

        # Validate priority.
        if result.get("priority") not in ("P1", "P2", "P3", "P4"):
            result["priority"] = "P3"

        return result

    except Exception as exc:
        print(f"Warning: AI classification failed ({exc}). Falling back to rule-based classification.")
        return triage_ticket_rules(ticket_text)
