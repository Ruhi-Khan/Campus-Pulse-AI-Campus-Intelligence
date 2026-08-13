ISSUE_KEYWORDS = {

    "Internet Connectivity": [
        "internet",
        "wifi",
        "wi-fi",
        "network",
        "connection",
        "connectivity",
        "online",
        "loading",
        "website"
    ],

    "Assignment Clarity": [
        "assignment",
        "instructions",
        "question",
        "confusing",
        "unclear",
        "submission",
        "deadline"
    ],

    "Projector Problem": [
        "projector",
        "screen",
        "display",
        "presentation",
        "visual"
    ],

    "Canteen Seating": [
        "canteen",
        "seat",
        "seating",
        "table",
        "space",
        "crowded"
    ],

    "Library Noise": [
        "library",
        "noise",
        "noisy",
        "quiet",
        "sound"
    ],

    "Water Availability": [
        "water",
        "tap",
        "drinking",
        "washroom",
        "supply"
    ],

    "Classroom Seating": [
        "classroom",
        "chair",
        "bench",
        "seat",
        "seating"
    ],

    "Canteen Service": [
        "food",
        "canteen",
        "service",
        "staff",
        "queue",
        "waiting"
    ]
}


def explain_prediction(feedback, detected_issue):

    text = feedback.lower()

    matched_keywords = []

    if detected_issue in ISSUE_KEYWORDS:

        for keyword in ISSUE_KEYWORDS[detected_issue]:

            if keyword in text:

                matched_keywords.append(keyword)


    if len(matched_keywords) == 0:

        return "No strong keyword evidence found."


    keyword_text = ", ".join(
        matched_keywords
    )

    return (
        "Matched keywords: "
        + keyword_text
    )