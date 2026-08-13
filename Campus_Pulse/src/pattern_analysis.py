import pandas as pd


def analyze_location_patterns(df):

    location_analysis = (
        df.groupby(
            ["detected_issue", "location"]
        )
        .size()
        .reset_index(
            name="occurrences"
        )
        .sort_values(
            "occurrences",
            ascending=False
        )
    )

    return location_analysis


def analyze_time_patterns(df):

    time_analysis = (
        df.groupby(
            ["detected_issue", "time"]
        )
        .size()
        .reset_index(
            name="occurrences"
        )
        .sort_values(
            "occurrences",
            ascending=False
        )
    )

    return time_analysis


def analyze_issue_concentration(df):

    results = []

    for issue in df["detected_issue"].unique():

        issue_data = df[
            df["detected_issue"] == issue
        ]

        total = len(issue_data)

        if total == 0:
            continue

        location_counts = (
            issue_data["location"]
            .value_counts()
        )

        time_counts = (
            issue_data["time"]
            .value_counts()
        )

        top_location = location_counts.index[0]
        top_location_count = location_counts.iloc[0]

        top_time = time_counts.index[0]
        top_time_count = time_counts.iloc[0]

        location_concentration = (
            top_location_count / total
        )

        time_concentration = (
            top_time_count / total
        )

        results.append({
            "issue": issue,
            "total_occurrences": total,
            "top_location": top_location,
            "location_concentration": round(
                location_concentration, 2
            ),
            "top_time": top_time,
            "time_concentration": round(
                time_concentration, 2
            )
        })

    return pd.DataFrame(results)