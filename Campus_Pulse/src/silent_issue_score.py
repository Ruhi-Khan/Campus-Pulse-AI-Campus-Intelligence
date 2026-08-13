def calculate_silent_issue_score(
    frequency,
    severity,
    academic_impact,
    average_similarity,
    high_confidence_cases
):
    """
    Calculate the Silent Issue Score.

    The score combines:

    1. Frequency
    2. Severity
    3. Academic impact
    4. Similarity/confidence
    """

    # ------------------------------------------
    # 1. Frequency score
    # Maximum = 30
    # ------------------------------------------

    frequency_score = min(frequency * 5, 30)


    # ------------------------------------------
    # 2. Severity score
    # Maximum = 25
    # ------------------------------------------

    severity_points = {
        "Low": 5,
        "Medium": 15,
        "High": 25
    }

    severity_score = severity_points.get(
        severity,
        5
    )


    # ------------------------------------------
    # 3. Academic impact
    # Maximum = 20
    # ------------------------------------------

    academic_score = 20 if academic_impact else 0


    # ------------------------------------------
    # 4. Confidence score
    # Maximum = 15
    # ------------------------------------------

    if frequency > 0:

        confidence_ratio = (
            high_confidence_cases / frequency
        )

    else:
        confidence_ratio = 0


    confidence_score = round(
        confidence_ratio * 15
    )


    # ------------------------------------------
    # 5. Similarity score
    # Maximum = 10
    # ------------------------------------------

    similarity_score = round(
        average_similarity * 10
    )


    # ------------------------------------------
    # 6. Final score
    # ------------------------------------------

    total_score = (
        frequency_score
        + severity_score
        + academic_score
        + confidence_score
        + similarity_score
    )


    return min(total_score, 100)