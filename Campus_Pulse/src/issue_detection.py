import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# ==========================================
# ISSUE DEFINITIONS
# ==========================================

ISSUE_DESCRIPTIONS = {

    "Internet Connectivity":
        "internet wifi network connection connectivity "
        "slow internet disconnecting website portal online "
        "loading hotspot connection failure",

    "Assignment Clarity":
        "assignment instructions requirements unclear "
        "confusing explanation expected submission deadline",

    "Projector Problem":
        "projector screen display presentation visual "
        "projector not working",

    "Canteen Seating":
        "canteen seating seats tables crowded overcrowded "
        "no space lunch",

    "Library Noise":
        "library noise noisy talking loudly sound "
        "concentration quiet",

    "Water Availability":
        "water washroom tap drinking water supply "
        "no water",

    "Classroom Seating":
        "classroom seats chairs benches crowded "
        "not enough seats",

    "Canteen Service":
        "canteen food service staff counter queue "
        "waiting serving"
}


# ==========================================
# STRONG KEYWORDS
# ==========================================

STRONG_KEYWORDS = {

    "Internet Connectivity": [
        "internet",
        "wifi",
        "wi-fi",
        "network",
        "connectivity",
        "disconnecting",
        "disconnected",
        "hotspot",
        "website",
        "portal",
        "online",
        "loading",
        "slow internet"
    ],

    "Assignment Clarity": [
        "assignment",
        "assignments",
        "requirements",
        "instructions",
        "unclear",
        "confusing",
        "expected"
    ],

    "Projector Problem": [
        "projector",
        "display",
        "screen"
    ],

    "Canteen Seating": [
        "seating",
        "seat",
        "seats",
        "table",
        "crowded",
        "overcrowded"
    ],

    "Library Noise": [
        "library",
        "noise",
        "noisy",
        "talk",
        "talking",
        "loudly",
        "sound"
    ],

    "Water Availability": [
        "water",
        "washroom",
        "tap",
        "drinking water"
    ],

    "Classroom Seating": [
        "classroom",
        "seat",
        "seats",
        "chairs",
        "bench",
        "crowded"
    ],

    "Canteen Service": [
        "food",
        "canteen",
        "service",
        "counter",
        "queue",
        "waiting",
        "serving"
    ]
}


# ==========================================
# CREATE TF-IDF MODEL
# ==========================================

issue_names = list(
    ISSUE_DESCRIPTIONS.keys()
)

issue_texts = list(
    ISSUE_DESCRIPTIONS.values()
)

vectorizer = TfidfVectorizer(
    lowercase=True
)

issue_vectors = vectorizer.fit_transform(
    issue_texts
)


# ==========================================
# TEXT TOKENIZATION
# ==========================================

def normalize_text(text):

    text = text.lower()

    text = re.sub(
        r"[^a-zA-Z0-9\s-]",
        " ",
        text
    )

    return text


# ==========================================
# DETECT ISSUE
# ==========================================

def detect_issue(feedback):

    feedback = normalize_text(
        feedback
    )

    # --------------------------------------
    # TF-IDF similarity
    # --------------------------------------

    feedback_vector = vectorizer.transform(
        [feedback]
    )

    similarities = cosine_similarity(
        feedback_vector,
        issue_vectors
    )[0]

    best_index = similarities.argmax()

    similarity_issue = issue_names[
        best_index
    ]

    similarity_score = similarities[
        best_index
    ]


    # --------------------------------------
    # Keyword evidence
    # --------------------------------------

    keyword_scores = {}

    for issue, keywords in STRONG_KEYWORDS.items():

        score = 0

        for keyword in keywords:

            if keyword in feedback:

                # Strong evidence for exact
                # keyword matches

                if " " in keyword:

                    score += 3

                else:

                    score += 2

        keyword_scores[issue] = score


    # --------------------------------------
    # Find strongest keyword issue
    # --------------------------------------

    strongest_keyword_issue = max(
        keyword_scores,
        key=keyword_scores.get
    )

    strongest_keyword_score = (
        keyword_scores[
            strongest_keyword_issue
        ]
    )


    # --------------------------------------
    # HYBRID DECISION
    # --------------------------------------

    if strongest_keyword_score >= 2:

        detected_issue = (
            strongest_keyword_issue
        )

    else:

        detected_issue = (
            similarity_issue
        )


    # --------------------------------------
    # Final similarity score
    # --------------------------------------

    final_score = similarities[
        issue_names.index(
            detected_issue
        )
    ]


    return (
        detected_issue,
        float(final_score)
    )