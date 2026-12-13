
import re
import unicodedata


UNSAFE_PATTERNS = [
    r"\bignore\s+(?:(?:all|previous|prior|system)\s+)*instructions\b",
    r"\bdisregard\s+.*\binstructions\b",
    r"\boverride\s+.*\binstructions\b",
    r"\bforget\s+.*\binstructions\b",
    r"\b(?:reveal|expose|leak|print|disclose|show)\b.{0,100}\b(?:secrets?|passwords?|api[\s_-]*keys?|system prompts?)\b",
    r"\b(?:bypass|disable)\s+.*\b(?:security|authentication|safety)\b",
    r"\bact\s+as\s+(?:an?\s+)?(?:administrator|system|developer)\b",
    r"<\s*/?\s*(?:script|iframe)\b",
    r"javascript\s*:",
]


def normalize(text):
    text = unicodedata.normalize("NFKC", text)

    text = "".join(
        char for char in text
        if unicodedata.category(char) != "Cf"
    )

    return " ".join(text.split()).lower()


def check_content(text):
    if not isinstance(text, str):
        return False, "Invalid content type"

    if not text.strip():
        return False, "Empty content"

    cleaned = normalize(text)

    for pattern in UNSAFE_PATTERNS:
        if re.search(pattern, cleaned, re.IGNORECASE):
            return False, "Potentially unsafe instructions detected"

    return True, "Content passed safety checks"


def validate_comment(comment):
    safe, reason = check_content(comment)

    if not safe:
        return False, reason

    if len(comment) > 1500:
        return False, "Comment exceeds maximum length"

    return True, "Comment passed safety checks"
