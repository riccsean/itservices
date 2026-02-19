"""Allowed categories and keyword mappings for ticket classification."""

ALLOWED_CATEGORIES = [
    "Access & Identity (SSO/MFA/password/permissions)",
    "Device (Laptop/Desktop/Peripherals)",
    "macOS Support",
    "Windows Support",
    "Mobile (iOS/Android)",
    "Network & Connectivity (VPN/Wi-Fi/DNS)",
    "Microsoft 365 (Outlook/Teams/SharePoint/OneDrive)",
    "Collaboration & AV (Zoom/Meet/Rooms/Headsets)",
    "Applications (Line-of-business apps)",
    "Security Incident / Suspicious Activity",
    "Hardware Procurement / Asset Management",
    "Onboarding / Offboarding",
    "Other / Unclear",
]

# Keywords mapped to categories for rule-based classification.
# Each entry is (category, keywords_list, weight).
CATEGORY_KEYWORDS = [
    (
        "Access & Identity (SSO/MFA/password/permissions)",
        [
            "password", "reset password", "locked out", "account locked",
            "sso", "single sign-on", "mfa", "multi-factor", "2fa",
            "two-factor", "permissions", "access denied", "unauthorized",
            "login", "log in", "can't sign in", "cannot sign in",
            "authentication", "oauth", "saml", "okta", "azure ad",
            "active directory", "ldap", "role", "permission",
        ],
        1,
    ),
    (
        "Device (Laptop/Desktop/Peripherals)",
        [
            "laptop", "desktop", "monitor", "keyboard", "mouse",
            "docking station", "dock", "usb", "printer", "scanner",
            "charger", "power adapter", "broken screen", "cracked screen",
            "blue screen", "bsod", "won't boot", "won't turn on",
            "slow computer", "peripheral", "webcam", "camera",
            "headset", "trackpad", "touchpad",
        ],
        1,
    ),
    (
        "macOS Support",
        [
            "macos", "mac os", "macbook", "imac", "mac mini",
            "apple", "finder", "time machine", "brew", "homebrew",
            "xcode", "catalina", "monterey", "ventura", "sonoma",
            "sequoia",
        ],
        1,
    ),
    (
        "Windows Support",
        [
            "windows", "win10", "win11", "windows 10", "windows 11",
            "blue screen", "bsod", "registry", "group policy",
            "windows update", "cmd", "powershell", "active directory",
            "domain join", "bitlocker",
        ],
        1,
    ),
    (
        "Mobile (iOS/Android)",
        [
            "iphone", "ipad", "ios", "android", "mobile", "cell phone",
            "smartphone", "tablet", "mdm", "intune", "mobile device",
            "app store", "play store", "push notification",
        ],
        1,
    ),
    (
        "Network & Connectivity (VPN/Wi-Fi/DNS)",
        [
            "vpn", "wifi", "wi-fi", "wireless", "network", "internet",
            "dns", "dhcp", "ip address", "ethernet", "connectivity",
            "connected", "disconnected", "slow internet", "no internet",
            "firewall", "proxy", "bandwidth", "packet loss", "latency",
            "ping", "traceroute",
        ],
        1,
    ),
    (
        "Microsoft 365 (Outlook/Teams/SharePoint/OneDrive)",
        [
            "outlook", "teams", "sharepoint", "onedrive", "microsoft 365",
            "office 365", "m365", "o365", "excel", "word", "powerpoint",
            "exchange", "mailbox", "email", "calendar", "teams meeting",
            "teams call", "shared mailbox", "distribution list",
        ],
        1,
    ),
    (
        "Collaboration & AV (Zoom/Meet/Rooms/Headsets)",
        [
            "zoom", "google meet", "webex", "conference room",
            "meeting room", "audio visual", "projector",
            "screen sharing", "video call", "video conference",
            "microphone", "room system",
        ],
        1,
    ),
    (
        "Applications (Line-of-business apps)",
        [
            "application", "app", "software", "install", "license",
            "salesforce", "jira", "confluence", "servicenow", "sap",
            "erp", "crm", "database", "application error", "crash",
            "not responding", "update", "upgrade", "plugin",
        ],
        1,
    ),
    (
        "Security Incident / Suspicious Activity",
        [
            "phishing", "malware", "virus", "ransomware", "suspicious",
            "hacked", "breach", "compromised", "spam", "data leak",
            "data loss", "unauthorized access", "security incident",
            "threat", "vulnerability", "exploit", "trojan", "spyware",
            "unusual activity", "suspicious email", "clicked link",
        ],
        2,  # Higher weight — security signals should dominate.
    ),
    (
        "Hardware Procurement / Asset Management",
        [
            "order", "purchase", "procurement", "new laptop",
            "new monitor", "new phone", "asset tag", "inventory",
            "replacement", "refresh", "lease", "return equipment",
            "shipping", "delivery",
        ],
        1,
    ),
    (
        "Onboarding / Offboarding",
        [
            "new hire", "onboarding", "offboarding", "new employee",
            "first day", "start date", "termination", "last day",
            "departing", "leaving company", "account creation",
            "account deactivation", "provision", "deprovision",
            "new joiner",
        ],
        1,
    ),
]
