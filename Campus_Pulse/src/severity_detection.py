HIGH_WORDS = [
    "extremely",
    "unreliable",
    "affects my work",
    "no water",
    "difficult to concentrate"
]

MEDIUM_WORDS = [
    "slow",
    "difficult",
    "problem",
    "trouble",
    "overcrowded",
    "too long"
]


def detect_severity(text):

    text = text.lower()

    for word in HIGH_WORDS:
        if word in text:
            return "High"

    for word in MEDIUM_WORDS:
        if word in text:
            return "Medium"

    return "Low"