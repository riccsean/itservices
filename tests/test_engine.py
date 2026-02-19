"""Tests for the rule-based triage engine."""

from __future__ import annotations

import json

from triage.categories import ALLOWED_CATEGORIES
from triage.engine import (
    build_executive_summary,
    build_next_actions,
    build_questions,
    classify_category,
    classify_priority,
    triage_ticket_rules,
)


# ---------------------------------------------------------------------------
# Category classification
# ---------------------------------------------------------------------------

class TestClassifyCategory:
    def test_password_reset(self):
        text = "I can't log in, my password needs to be reset."
        assert classify_category(text) == "Access & Identity (SSO/MFA/password/permissions)"

    def test_vpn_issue(self):
        text = "My VPN keeps disconnecting when I work from home."
        assert classify_category(text) == "Network & Connectivity (VPN/Wi-Fi/DNS)"

    def test_outlook_issue(self):
        text = "Outlook keeps crashing when I try to open my calendar."
        assert classify_category(text) == "Microsoft 365 (Outlook/Teams/SharePoint/OneDrive)"

    def test_phishing_email(self):
        text = "I received a suspicious phishing email pretending to be from IT."
        assert classify_category(text) == "Security Incident / Suspicious Activity"

    def test_new_hire(self):
        text = "We have a new hire starting on Monday, need to set up all accounts."
        assert classify_category(text) == "Onboarding / Offboarding"

    def test_laptop_broken(self):
        text = "My laptop screen is cracked and I can't see anything."
        assert classify_category(text) == "Device (Laptop/Desktop/Peripherals)"

    def test_zoom_room(self):
        text = "The Zoom system in the conference room is not working."
        assert classify_category(text) == "Collaboration & AV (Zoom/Meet/Rooms/Headsets)"

    def test_new_laptop_order(self):
        text = "I need to order a new laptop for a team member."
        assert classify_category(text) == "Hardware Procurement / Asset Management"

    def test_macos_issue(self):
        text = "My MacBook keeps freezing after the latest macOS update."
        assert classify_category(text) == "macOS Support"

    def test_windows_bsod(self):
        text = "I keep getting a blue screen on my Windows 11 machine."
        # Could match Device or Windows — Windows should win due to specificity.
        cat = classify_category(text)
        assert cat in ["Windows Support", "Device (Laptop/Desktop/Peripherals)"]

    def test_iphone_mdm(self):
        text = "My iPhone is not enrolling in the MDM system."
        assert classify_category(text) == "Mobile (iOS/Android)"

    def test_unclear_ticket(self):
        text = "Something is wrong. Please help."
        assert classify_category(text) == "Other / Unclear"

    def test_app_install(self):
        text = "I need Salesforce installed on my machine, also Jira is not loading."
        assert classify_category(text) == "Applications (Line-of-business apps)"


# ---------------------------------------------------------------------------
# Priority classification
# ---------------------------------------------------------------------------

class TestClassifyPriority:
    def test_p1_outage(self):
        assert classify_priority("Entire company-wide outage, all users affected.") == "P1"

    def test_p1_security(self):
        assert classify_priority("We have a ransomware attack in progress.") == "P1"

    def test_p1_executive(self):
        assert classify_priority("The CEO cannot access their email.") == "P1"

    def test_p2_blocked(self):
        assert classify_priority("I am completely blocked and cannot work on anything.") == "P2"

    def test_p2_deadline(self):
        assert classify_priority("I have a deadline today and need this fixed ASAP.") == "P2"

    def test_p3_workaround(self):
        assert classify_priority("The issue is intermittent, I have a workaround for now.") == "P3"

    def test_p4_howto(self):
        assert classify_priority("How do I change my display name in Teams?") == "P4"

    def test_p4_question(self):
        assert classify_priority("Just a question — is it possible to add a second monitor?") == "P4"

    def test_default_p3(self):
        assert classify_priority("My printer is not working.") == "P3"


# ---------------------------------------------------------------------------
# Full triage output structure
# ---------------------------------------------------------------------------

class TestTriageTicketRules:
    def test_output_has_all_fields(self):
        result = triage_ticket_rules("I can't log in to my account.")
        assert "category" in result
        assert "priority" in result
        assert "reasoning_short" in result
        assert "executive_summary" in result
        assert "next_actions" in result
        assert "questions_to_ask" in result

    def test_category_in_allowed_list(self):
        result = triage_ticket_rules("My VPN is broken and I can't connect.")
        assert result["category"] in ALLOWED_CATEGORIES

    def test_priority_is_valid(self):
        result = triage_ticket_rules("Some random issue.")
        assert result["priority"] in ("P1", "P2", "P3", "P4")

    def test_summary_is_list(self):
        result = triage_ticket_rules("Outlook keeps crashing.")
        assert isinstance(result["executive_summary"], list)
        assert len(result["executive_summary"]) >= 2

    def test_actions_is_list(self):
        result = triage_ticket_rules("Need a password reset.")
        assert isinstance(result["next_actions"], list)
        assert len(result["next_actions"]) >= 3

    def test_questions_is_list(self):
        result = triage_ticket_rules("Something is broken.")
        assert isinstance(result["questions_to_ask"], list)

    def test_output_is_valid_json(self):
        result = triage_ticket_rules("Company-wide email outage affecting all users.")
        serialized = json.dumps(result)
        parsed = json.loads(serialized)
        assert parsed == result

    def test_p1_security_ticket(self):
        text = (
            "URGENT: I received a suspicious email and accidentally clicked the link. "
            "Now my computer is acting strange and I think it might have malware. "
            "Several other people in the department got the same email."
        )
        result = triage_ticket_rules(text)
        assert result["category"] == "Security Incident / Suspicious Activity"
        # Phishing + suspicious should be high priority
        assert result["priority"] in ("P1", "P2")

    def test_p4_howto_ticket(self):
        text = "How do I set up an out-of-office reply in Outlook?"
        result = triage_ticket_rules(text)
        assert result["priority"] == "P4"
        assert result["category"] == "Microsoft 365 (Outlook/Teams/SharePoint/OneDrive)"


# ---------------------------------------------------------------------------
# Helper function tests
# ---------------------------------------------------------------------------

class TestBuildExecutiveSummary:
    def test_p1_summary(self):
        bullets = build_executive_summary("outage", "Network & Connectivity (VPN/Wi-Fi/DNS)", "P1")
        assert any("critical" in b.lower() for b in bullets)

    def test_summary_length(self):
        bullets = build_executive_summary("test ticket", "Other / Unclear", "P3")
        assert 2 <= len(bullets) <= 4


class TestBuildNextActions:
    def test_actions_length(self):
        actions = build_next_actions("Access & Identity (SSO/MFA/password/permissions)", "P2")
        assert 3 <= len(actions) <= 6

    def test_p1_immediate_ack(self):
        actions = build_next_actions("Security Incident / Suspicious Activity", "P1")
        assert any("immediately" in a.lower() for a in actions)


class TestBuildQuestions:
    def test_asks_about_timing(self):
        questions = build_questions("My laptop is broken.", "Device (Laptop/Desktop/Peripherals)")
        assert any("when" in q.lower() for q in questions)

    def test_no_duplicate_device_question_when_device_mentioned(self):
        questions = build_questions(
            "My MacBook Pro laptop won't turn on since yesterday.",
            "Device (Laptop/Desktop/Peripherals)",
        )
        # Should not ask "what device" since laptop and MacBook are mentioned.
        assert not any("what device" in q.lower() for q in questions)
