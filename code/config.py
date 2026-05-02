# --- RETRIEVAL SETTINGS ---
TOP_K_RESULTS = 1

# --- ESCALATION KEYWORDS ---
# Trigger ESCALATED status
ESCALATION_KEYWORDS = [
    "fraud", "legal", "lawyer", "sue", "lawsuit",
    "unauthorized charge", "refund", "dispute",
    "hacked", "security breach", "compromised", "data breach",
    "cancel subscription", "delete my data", "gdpr",
    "access denied", "cannot login", "account locked" # Technical issues often need humans
]

# --- REQUEST TYPE KEYWORDS ---
# Used to classify into: product_issue, feature_request, bug, invalid

KEYWORDS_BUG = [
    "error", "crash", "broken", "fail", "bug", "exception", 
    "not working", "404", "500", "timeout", "corrupt"
]

KEYWORDS_FEATURE = [
    "add feature", "suggest", "can you add", "i wish", "new feature",
    "improve", "enhance", "ability to", "support for"
]

KEYWORDS_INVALID = [
    "hello", "test", "asdf", "123", "irrelevant", "spam", "marketing"
]

# --- RESPONSE GENERATION SETTINGS ---
RESPONSE_TEMPLATE = """
Based on our documentation, here is the information you requested:

{context}

If this does not resolve your issue, please reply with more details.
"""