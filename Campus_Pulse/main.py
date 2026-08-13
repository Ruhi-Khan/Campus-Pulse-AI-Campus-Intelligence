import os
import pandas as pd

from src.explainability import explain_prediction
from src.data_preprocessing import load_data, preprocess_data
from src.issue_detection import detect_issue
from src.severity_detection import detect_severity
from src.silent_issue_score import calculate_silent_issue_score
from src.pattern_analysis import (
    analyze_location_patterns,
    analyze_time_patterns,
    analyze_issue_concentration
)

# ==========================================
# 1. FILE PATHS
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_FILE = os.path.join(
    BASE_DIR,
    "data",
    "student_feedback.csv"
)

RESULTS_DIR = os.path.join(
    BASE_DIR,
    "results"
)

os.makedirs(RESULTS_DIR, exist_ok=True)


# ==========================================
# 2. CONFIDENCE FUNCTION
# ==========================================

def get_confidence(similarity_score):

    if similarity_score >= 0.60:
        return "High"

    elif similarity_score >= 0.35:
        return "Medium"

    elif similarity_score >= 0.08:
        return "Low"

    else:
        return "Very Low"


# ==========================================
# 3. START CAMPUS PULSE
# ==========================================

print("\n======================================")
print("        CAMPUS PULSE")
print("======================================")


# ==========================================
# 4. LOAD DATA
# ==========================================

print("\nLoading student feedback...")

df = load_data(DATA_FILE)

print(f"Loaded {len(df)} feedback records.")


# ==========================================
# 5. PREPROCESS FEEDBACK
# ==========================================

print("\nCleaning feedback...")

df = preprocess_data(df)


# ==========================================
# 6. DETECT ISSUES
# ==========================================

print("Detecting campus issues...")

issue_results = df["clean_feedback"].apply(
    detect_issue
)


# Extract issue

df["detected_issue"] = issue_results.apply(
    lambda result: result[0]
)


# Extract similarity

df["similarity_score"] = issue_results.apply(
    lambda result: round(result[1], 3)
)


# ==========================================
# 7. DETECT CONFIDENCE
# ==========================================

df["confidence"] = df["similarity_score"].apply(
    get_confidence
)
df["explanation"] = df.apply(
    lambda row: explain_prediction(
        row["clean_feedback"],
        row["detected_issue"]
    ),
    axis=1
)


# ==========================================
# 8. DETECT SEVERITY
# ==========================================

print("Detecting severity...")

df["severity"] = df["clean_feedback"].apply(
    detect_severity
)


# ==========================================
# 9. SAVE PROCESSED FEEDBACK
# ==========================================

processed_file = os.path.join(
    RESULTS_DIR,
    "processed_feedback.csv"
)

df.to_csv(
    processed_file,
    index=False
)


# ==========================================
# 10. CREATE ISSUE DATA
# ==========================================

issue_rows = []

for _, row in df.iterrows():

    issue_rows.append({
        "issue": row["detected_issue"],
        "severity": row["severity"],
        "location": row["location"],
        "time": row["time"],
        "similarity_score": row["similarity_score"],
        "confidence": row["confidence"]
    })


issue_df = pd.DataFrame(issue_rows)


# ==========================================
# 11. CREATE ISSUE SUMMARY
# ==========================================

summary = (
    issue_df
    .groupby("issue")
    .agg(
        frequency=("issue", "count"),

        high_severity_cases=(
            "severity",
            lambda x: (x == "High").sum()
        ),

        average_similarity=(
            "similarity_score",
            "mean"
        ),

        high_confidence_cases=(
            "confidence",
            lambda x: (x == "High").sum()
        )
    )
    .reset_index()
)


# Round similarity

summary["average_similarity"] = (
    summary["average_similarity"]
    .round(3)
)


# ==========================================
# 12. CALCULATE SILENT ISSUE SCORE
# ==========================================

scores = []

for _, row in summary.iterrows():

    # Determine severity

    if row["high_severity_cases"] > 0:
        severity = "High"

    else:
        severity = "Medium"


    # Academic impact

    academic_issues = [
        "Internet Connectivity",
        "Projector Problem",
        "Assignment Clarity"
    ]

    academic_impact = (
        row["issue"] in academic_issues
    )


    # Calculate score

    score = calculate_silent_issue_score(
    frequency=row["frequency"],
    severity=severity,
    academic_impact=academic_impact,
    average_similarity=row["average_similarity"],
    high_confidence_cases=row["high_confidence_cases"]
)


    scores.append(score)


summary["silent_issue_score"] = scores


# ==========================================
# 13. SORT RESULTS
# ==========================================

summary = summary.sort_values(
    by="silent_issue_score",
    ascending=False
)


# ==========================================
# 14. SAVE ISSUE RESULTS
# ==========================================

summary_file = os.path.join(
    RESULTS_DIR,
    "issue_scores.csv"
)

summary.to_csv(
    summary_file,
    index=False
)


# ==========================================
# 15. DISPLAY RESULTS
# ==========================================

print("\n======================================")
print("       DETECTED CAMPUS ISSUES")
print("======================================")

print(
    summary.to_string(index=False)
)


# ==========================================
# 16. FILE INFORMATION
# ==========================================

print("\n======================================")
print("Files generated:")
print("======================================")

print(processed_file)
print(summary_file)


# ==========================================
# 17. FINISHED
# ==========================================

# ==========================================
# 18. LOCATION AND TIME PATTERN ANALYSIS
# ==========================================

print("\n======================================")
print("       CAMPUS PROBLEM PATTERNS")
print("======================================")


location_patterns = analyze_location_patterns(df)

time_patterns = analyze_time_patterns(df)

concentration = analyze_issue_concentration(df)


# ==========================================
# 19. SAVE PATTERN RESULTS
# ==========================================

location_file = os.path.join(
    RESULTS_DIR,
    "location_patterns.csv"
)

time_file = os.path.join(
    RESULTS_DIR,
    "time_patterns.csv"
)

concentration_file = os.path.join(
    RESULTS_DIR,
    "issue_concentration.csv"
)


location_patterns.to_csv(
    location_file,
    index=False
)

time_patterns.to_csv(
    time_file,
    index=False
)

concentration.to_csv(
    concentration_file,
    index=False
)


# ==========================================
# 20. DISPLAY LOCATION PATTERNS
# ==========================================

print("\nTop Location Patterns:\n")

print(
    location_patterns
    .head(10)
    .to_string(index=False)
)


# ==========================================
# 21. DISPLAY TIME PATTERNS
# ==========================================

print("\nTop Time Patterns:\n")

print(
    time_patterns
    .head(10)
    .to_string(index=False)
)


# ==========================================
# 22. DISPLAY CONCENTRATION
# ==========================================

print("\nIssue Concentration:\n")

print(
    concentration
    .to_string(index=False)
)


# ==========================================
# 23. FINAL MESSAGE
# ==========================================

print("\nCampus Pulse analysis completed successfully!")
print("\nCampus Pulse analysis completed successfully!")