from flask import Flask, render_template_string, request, redirect
import pandas as pd
import os
import json
import webbrowser
import threading
import time

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RESULTS_DIR = os.path.join(BASE_DIR, "results")

ISSUE_FILE = os.path.join(RESULTS_DIR, "issue_scores.csv")
FEEDBACK_FILE = os.path.join(RESULTS_DIR, "processed_feedback.csv")


# =========================================================
# LOAD DATA
# =========================================================

def load_issue_data():
    if not os.path.exists(ISSUE_FILE):
        return pd.DataFrame()

    try:
        df = pd.read_csv(ISSUE_FILE)
        df.columns = [str(c).strip() for c in df.columns]
        return df
    except Exception:
        return pd.DataFrame()


def load_feedback():
    if not os.path.exists(FEEDBACK_FILE):
        return pd.DataFrame()

    try:
        df = pd.read_csv(FEEDBACK_FILE)
        df.columns = [str(c).strip() for c in df.columns]
        return df
    except Exception:
        return pd.DataFrame()


issues = load_issue_data()
feedback = load_feedback()


# =========================================================
# HELPERS
# =========================================================

def number(value):
    try:
        if pd.isna(value):
            return 0
        return int(float(value))
    except Exception:
        return 0


def decimal(value):
    try:
        if pd.isna(value):
            return 0
        return float(value)
    except Exception:
        return 0


def get_issue_column():
    possible = [
        "issue",
        "detected_issue",
        "Issue",
        "Detected Issue"
    ]

    for col in possible:
        if col in issues.columns:
            return col

    return None


def get_feedback_issue_column():
    possible = [
        "detected_issue",
        "issue",
        "Detected Issue"
    ]

    for col in possible:
        if col in feedback.columns:
            return col

    return None


def refresh_data():
    global issues
    global feedback
    global ISSUE_COLUMN
    global FEEDBACK_ISSUE_COLUMN

    issues = load_issue_data()
    feedback = load_feedback()

    ISSUE_COLUMN = get_issue_column()
    FEEDBACK_ISSUE_COLUMN = get_feedback_issue_column()


ISSUE_COLUMN = get_issue_column()
FEEDBACK_ISSUE_COLUMN = get_feedback_issue_column()


def get_top_issue():
    if issues.empty or not ISSUE_COLUMN:
        return "No data"

    if "silent_issue_score" not in issues.columns:
        return str(issues.iloc[0][ISSUE_COLUMN])

    row = issues.sort_values(
        "silent_issue_score",
        ascending=False
    ).iloc[0]

    return str(row[ISSUE_COLUMN])


def get_total_feedback():
    return len(feedback)


def get_total_issues():
    if issues.empty:
        return 0

    return len(issues)


def get_high_severity():
    if issues.empty:
        return 0

    if "high_severity_cases" not in issues.columns:
        return 0

    return int(
        pd.to_numeric(
            issues["high_severity_cases"],
            errors="coerce"
        ).fillna(0).sum()
    )


def get_average_score():
    if issues.empty or "silent_issue_score" not in issues.columns:
        return 0

    return round(
        pd.to_numeric(
            issues["silent_issue_score"],
            errors="coerce"
        ).fillna(0).mean()
    )


def get_critical_count():
    if issues.empty or "silent_issue_score" not in issues.columns:
        return 0

    scores = pd.to_numeric(
        issues["silent_issue_score"],
        errors="coerce"
    ).fillna(0)

    return int((scores >= 70).sum())


# =========================================================
# COMMON HTML
# =========================================================

HTML = """
<!DOCTYPE html>
<html>

<head>

<title>Campus Pulse | AI Campus Intelligence</title>

<meta name="viewport" content="width=device-width, initial-scale=1">

<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>

<style>

* {
    box-sizing: border-box;
}

html {
    scroll-behavior: smooth;
}

body {
    margin: 0;
    font-family: Inter, Arial, Helvetica, sans-serif;
    background:
        radial-gradient(
            circle at 80% 10%,
            rgba(94, 84, 255, 0.10),
            transparent 30%
        ),
        #070a14;
    color: #f5f7ff;
}


/* =====================================================
   SIDEBAR
   ===================================================== */

.sidebar {
    position: fixed;
    left: 0;
    top: 0;
    width: 255px;
    height: 100vh;
    background: rgba(12, 16, 32, 0.96);
    border-right: 1px solid #202640;
    padding: 28px 18px;
    z-index: 100;
    backdrop-filter: blur(12px);
}

.logo {
    font-size: 27px;
    font-weight: 800;
    letter-spacing: -0.8px;
    padding-left: 8px;
}

.logo span {
    color: #756cff;
}

.subtitle {
    color: #777f9c;
    font-size: 12px;
    margin: 8px 8px 35px;
    letter-spacing: 0.4px;
}

.nav-label {
    color: #555d78;
    font-size: 10px;
    font-weight: bold;
    letter-spacing: 1.4px;
    padding: 0 10px 10px;
}

.nav a {
    display: flex;
    align-items: center;
    gap: 12px;
    text-decoration: none;
    color: #9da5bd;
    padding: 13px 15px;
    margin: 6px 0;
    border-radius: 11px;
    transition: all 0.2s ease;
    font-size: 14px;
    font-weight: 500;
}

.nav a:hover {
    background: #171c33;
    color: white;
    transform: translateX(2px);
}

.nav a.active {
    background: linear-gradient(
        100deg,
        #5759ed,
        #795dff
    );
    color: white;
    box-shadow:
        0 8px 25px rgba(100, 90, 255, .22);
}

.nav-icon {
    width: 25px;
    min-width: 25px;
    text-align: center;
    font-size: 17px;
}

.sidebar-bottom {
    position: absolute;
    bottom: 25px;
    left: 18px;
    right: 18px;
    background: #11162a;
    border: 1px solid #202640;
    border-radius: 12px;
    padding: 14px;
}

.system-dot {
    display: inline-block;
    width: 8px;
    height: 8px;
    background: #53d998;
    border-radius: 50%;
    margin-right: 7px;
    box-shadow: 0 0 10px rgba(83,217,152,.7);
}

.system-text {
    font-size: 12px;
    color: #9da5bd;
}


/* =====================================================
   MAIN
   ===================================================== */

.main {
    margin-left: 255px;
    padding: 32px 42px 60px;
    min-height: 100vh;
}

.topbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 35px;
}

.breadcrumb {
    color: #606982;
    font-size: 12px;
}

.breadcrumb span {
    color: #aab1c7;
}

.refresh-btn {
    text-decoration: none;
    color: #c8cdf0;
    background: #11162a;
    border: 1px solid #292f4b;
    padding: 9px 14px;
    border-radius: 9px;
    font-size: 12px;
    transition: .2s;
}

.refresh-btn:hover {
    border-color: #7067ff;
    color: white;
}


/* =====================================================
   HEADER
   ===================================================== */

.header {
    margin-bottom: 28px;
}

.header h1 {
    margin: 0;
    font-size: 34px;
    letter-spacing: -1px;
}

.header p {
    color: #858da7;
    margin-top: 9px;
    font-size: 14px;
}


/* =====================================================
   CARDS
   ===================================================== */

.cards {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
    margin-bottom: 25px;
}

.card {
    background: linear-gradient(
        145deg,
        #11162a,
        #0e1324
    );
    border: 1px solid #202640;
    border-radius: 15px;
    padding: 21px;
    transition: all .2s ease;
}

.card:hover {
    border-color: #353c66;
    transform: translateY(-2px);
    box-shadow: 0 12px 30px rgba(0,0,0,.18);
}

.card-title {
    color: #737c99;
    font-size: 10px;
    font-weight: bold;
    letter-spacing: 1.1px;
    margin-bottom: 12px;
}

.card-value {
    font-size: 29px;
    font-weight: 750;
    letter-spacing: -0.5px;
}

.card-info {
    color: #756cff;
    font-size: 11px;
    margin-top: 8px;
}


/* =====================================================
   PANELS
   ===================================================== */

.panel {
    background: rgba(17, 22, 42, .94);
    border: 1px solid #202640;
    border-radius: 15px;
    padding: 24px;
    margin-bottom: 22px;
}

.panel h2 {
    margin: 0 0 8px;
    font-size: 18px;
}

.panel-description {
    color: #858da7;
    font-size: 13px;
    margin-bottom: 20px;
    line-height: 1.6;
}


/* =====================================================
   HERO ALERT
   ===================================================== */

.alert {
    position: relative;
    overflow: hidden;
    background:
        linear-gradient(
            135deg,
            rgba(108,99,255,.16),
            rgba(37,211,169,.06)
        );
    border: 1px solid #393e72;
    border-radius: 16px;
    padding: 24px;
    margin-bottom: 24px;
}

.alert::after {
    content: "";
    position: absolute;
    width: 160px;
    height: 160px;
    right: -60px;
    top: -80px;
    background: rgba(108,99,255,.13);
    border-radius: 50%;
    filter: blur(2px);
}

.alert-title {
    color: #8e87ff;
    font-weight: bold;
    font-size: 11px;
    letter-spacing: 1px;
    margin-bottom: 9px;
}

.alert-main {
    font-size: 25px;
    font-weight: bold;
}

.alert-sub {
    color: #858da7;
    font-size: 13px;
    margin-top: 8px;
}


/* =====================================================
   TABLE
   ===================================================== */

.table-wrap {
    overflow-x: auto;
}

table {
    width: 100%;
    border-collapse: collapse;
}

th {
    color: #727b97;
    text-align: left;
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: .8px;
    padding: 13px;
    border-bottom: 1px solid #252b43;
    white-space: nowrap;
}

td {
    padding: 14px 13px;
    border-bottom: 1px solid #1c2238;
    color: #cbd0df;
    font-size: 13px;
}

tr:hover {
    background: #151a30;
}

td strong {
    color: #f1f3fa;
}


/* =====================================================
   BADGES
   ===================================================== */

.badge {
    display: inline-block;
    padding: 5px 10px;
    border-radius: 20px;
    font-size: 10px;
    font-weight: bold;
    letter-spacing: .3px;
}

.high {
    background: #3b1720;
    color: #ff7185;
    border: 1px solid #632632;
}

.medium {
    background: #3a3014;
    color: #f5c95c;
    border: 1px solid #5c4b1c;
}

.low {
    background: #173629;
    color: #65db9a;
    border: 1px solid #245b42;
}


/* =====================================================
   GRID
   ===================================================== */

.grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 22px;
}


/* =====================================================
   RESULT ITEMS
   ===================================================== */

.result-item {
    padding: 12px 14px;
    border-radius: 9px;
    margin: 8px 0;
    font-size: 13px;
    border: 1px solid transparent;
}

.result-item.success {
    background: rgba(48, 209, 138, .08);
    border-color: rgba(48, 209, 138, .20);
    color: #6ce5a5;
}

.result-item.warning {
    background: rgba(245, 201, 92, .08);
    border-color: rgba(245, 201, 92, .20);
    color: #f5d574;
}

.result-item.ai {
    background: rgba(112, 103, 255, .10);
    border-color: rgba(112, 103, 255, .25);
    color: #aaa4ff;
}


/* =====================================================
   BUTTONS
   ===================================================== */

.btn {
    display: inline-block;
    padding: 12px 20px;
    border: none;
    border-radius: 10px;
    background: linear-gradient(
        100deg,
        #5b5cf0,
        #795dff
    );
    color: white;
    font-weight: bold;
    font-size: 13px;
    cursor: pointer;
    transition: .2s;
}

.btn:hover {
    transform: translateY(-1px);
    box-shadow: 0 8px 20px rgba(100,90,255,.25);
}

textarea {
    width: 100%;
    background: #0b1020;
    color: #dce1f5;
    border: 1px solid #303657;
    border-radius: 12px;
    padding: 17px;
    font-size: 13px;
    line-height: 1.6;
    resize: vertical;
    outline: none;
}

textarea:focus {
    border-color: #7067ff;
    box-shadow: 0 0 0 3px rgba(112,103,255,.08);
}


/* =====================================================
   PROGRESS
   ===================================================== */

.progress {
    height: 7px;
    width: 100%;
    background: #20263b;
    border-radius: 10px;
    overflow: hidden;
    margin-top: 10px;
}

.progress-bar {
    height: 100%;
    background: linear-gradient(
        90deg,
        #5b5cf0,
        #7b61ff
    );
    border-radius: 10px;
}


/* =====================================================
   EMPTY
   ===================================================== */

.empty {
    padding: 35px;
    text-align: center;
    color: #777f99;
}


/* =====================================================
   FOOTER
   ===================================================== */

.footer {
    text-align: center;
    color: #4e5670;
    font-size: 11px;
    margin-top: 35px;
}


/* =====================================================
   RESPONSIVE
   ===================================================== */

@media(max-width: 1100px) {

    .cards {
        grid-template-columns: repeat(2, 1fr);
    }

}

@media(max-width: 850px) {

    .sidebar {
        width: 210px;
    }

    .main {
        margin-left: 210px;
        padding: 25px;
    }

    .grid {
        grid-template-columns: 1fr;
    }

}

@media(max-width: 650px) {

    .sidebar {
        position: relative;
        width: 100%;
        height: auto;
    }

    .sidebar-bottom {
        position: relative;
        bottom: auto;
        left: auto;
        right: auto;
        margin-top: 25px;
    }

    .main {
        margin-left: 0;
        padding: 20px;
    }

    .cards {
        grid-template-columns: 1fr;
    }

    .header h1 {
        font-size: 27px;
    }

}

</style>

</head>


<body>


<!-- =====================================================
     SIDEBAR
     ===================================================== -->

<div class="sidebar">

    <div class="logo">
        Campus <span>Pulse</span>
    </div>

    <div class="subtitle">
        AI Campus Intelligence
    </div>

    <div class="nav-label">
        ANALYTICS
    </div>

    <div class="nav">

        <a href="/" class="{{ 'active' if page == 'dashboard' else '' }}">
            <span class="nav-icon">🏠</span>
            Dashboard
        </a>

        <a href="/issues" class="{{ 'active' if page == 'issues' else '' }}">
            <span class="nav-icon">🔍</span>
            Issue Detection
        </a>

        <a href="/patterns" class="{{ 'active' if page == 'patterns' else '' }}">
            <span class="nav-icon">📊</span>
            Campus Patterns
        </a>

        <a href="/warnings" class="{{ 'active' if page == 'warnings' else '' }}">
            <span class="nav-icon">⚠️</span>
            Early Warnings
        </a>

        <a href="/comparison" class="{{ 'active' if page == 'comparison' else '' }}">
            <span class="nav-icon">✨</span>
            AI Comparison
        </a>

    </div>


    <div class="sidebar-bottom">

        <span class="system-dot"></span>

        <span class="system-text">
            Analysis system active
        </span>

    </div>

</div>


<!-- =====================================================
     MAIN
     ===================================================== -->

<div class="main">

    <div class="topbar">

        <div class="breadcrumb">
            CAMPUS PULSE
            /
            <span>
                {{ page|capitalize }}
            </span>
        </div>

        <a href="/refresh" class="refresh-btn">
            ↻ Refresh Data
        </a>

    </div>


    {{ content | safe }}


    <div class="footer">
        Campus Pulse • AI-powered campus intelligence
    </div>

</div>


</body>

</html>
"""


# =========================================================
# REFRESH
# =========================================================

@app.route("/refresh")
def refresh():

    refresh_data()

    return redirect(request.referrer or "/")


# =========================================================
# DASHBOARD
# =========================================================

@app.route("/")
def dashboard():

    top_issue = get_top_issue()

    names = []
    scores = []

    if not issues.empty and ISSUE_COLUMN:

        names = issues[ISSUE_COLUMN].astype(str).tolist()

        if "silent_issue_score" in issues.columns:

            scores = [
                number(x)
                for x in issues["silent_issue_score"]
            ]

    chart_names = json.dumps(names)
    chart_scores = json.dumps(scores)


    content = f"""

    <div class="header">

        <h1>Campus Overview</h1>

        <p>
            Discover hidden problems and emerging patterns
            across your campus.
        </p>

    </div>


    <div class="alert">

        <div class="alert-title">
            🔥 MOST IMPORTANT DETECTED ISSUE
        </div>

        <div class="alert-main">
            {top_issue}
        </div>

        <div class="alert-sub">
            Based on frequency, severity, confidence and
            Silent Issue Score analysis.
        </div>

    </div>


    <div class="cards">

        <div class="card">

            <div class="card-title">
                STUDENT EXPERIENCES
            </div>

            <div class="card-value">
                {get_total_feedback()}
            </div>

            <div class="card-info">
                Feedback records analyzed
            </div>

        </div>


        <div class="card">

            <div class="card-title">
                CAMPUS ISSUES
            </div>

            <div class="card-value">
                {get_total_issues()}
            </div>

            <div class="card-info">
                Unique issues detected
            </div>

        </div>


        <div class="card">

            <div class="card-title">
                HIGH SEVERITY
            </div>

            <div class="card-value">
                {get_high_severity()}
            </div>

            <div class="card-info">
                Cases requiring attention
            </div>

        </div>


        <div class="card">

            <div class="card-title">
                AVG SILENT SCORE
            </div>

            <div class="card-value">
                {get_average_score()}
            </div>

            <div class="card-info">
                Overall campus risk indicator
            </div>

        </div>

    </div>


    <div class="grid">

        <div class="panel">

            <h2>Silent Issue Score</h2>

            <div class="panel-description">
                Higher scores indicate issues that may deserve
                attention even when students do not formally complain.
            </div>

            <canvas id="issueChart"></canvas>

        </div>


        <div class="panel">

            <h2>Campus Intelligence</h2>

            <div class="panel-description">
                Current system-level analysis.
            </div>


            <div style="margin-bottom:20px;">

                <div style="
                    display:flex;
                    justify-content:space-between;
                    font-size:13px;
                ">

                    <span>Issues requiring monitoring</span>

                    <strong>
                        {get_critical_count()}
                    </strong>

                </div>

                <div class="progress">

                    <div
                        class="progress-bar"
                        style="
                            width:{
                                min(
                                    get_critical_count() /
                                    max(get_total_issues(), 1) * 100,
                                    100
                                )
                            }%;
                        "
                    ></div>

                </div>

            </div>


            <div class="card">

                <div class="card-title">
                    TOP PRIORITY
                </div>

                <div style="
                    font-size:19px;
                    font-weight:bold;
                    margin-bottom:8px;
                ">
                    {top_issue}
                </div>

                <div class="card-info">
                    Highest Silent Issue Score
                </div>

            </div>

        </div>

    </div>


    <div class="panel">

        <h2>How Campus Pulse Works</h2>

        <div class="panel-description">
            The system converts raw student feedback into
            actionable campus intelligence.
        </div>


        <div class="cards">

            <div class="card">

                <div class="card-title">
                    01 • COLLECT
                </div>

                <div style="font-size:15px;font-weight:bold;">
                    Student Feedback
                </div>

                <div class="card-info">
                    Raw experiences are collected.
                </div>

            </div>


            <div class="card">

                <div class="card-title">
                    02 • DETECT
                </div>

                <div style="font-size:15px;font-weight:bold;">
                    Issue Detection
                </div>

                <div class="card-info">
                    NLP identifies recurring problems.
                </div>

            </div>


            <div class="card">

                <div class="card-title">
                    03 • ANALYZE
                </div>

                <div style="font-size:15px;font-weight:bold;">
                    Pattern Analysis
                </div>

                <div class="card-info">
                    Location and time patterns are found.
                </div>

            </div>


            <div class="card">

                <div class="card-title">
                    04 • PREDICT
                </div>

                <div style="font-size:15px;font-weight:bold;">
                    Early Warnings
                </div>

                <div class="card-info">
                    Emerging problems are highlighted.
                </div>

            </div>

        </div>

    </div>


    <script>

    const issueNames = {chart_names};
    const issueScores = {chart_scores};

    new Chart(
        document.getElementById("issueChart"),
        {{

            type: "bar",

            data: {{

                labels: issueNames,

                datasets: [{{

                    label: "Silent Issue Score",

                    data: issueScores,

                    borderRadius: 7,

                    backgroundColor:
                        "rgba(112,103,255,0.72)"

                }}]

            }},

            options: {{

                responsive: true,

                plugins: {{

                    legend: {{

                        labels: {{

                            color: "#cbd0df"

                        }}

                    }}

                }},

                scales: {{

                    x: {{

                        ticks: {{

                            color: "#858da7"

                        }},

                        grid: {{

                            color: "rgba(255,255,255,0.03)"

                        }}

                    }},

                    y: {{

                        beginAtZero: true,

                        max: 100,

                        ticks: {{

                            color: "#858da7"

                        }},

                        grid: {{

                            color: "rgba(255,255,255,0.04)"

                        }}

                    }}

                }}

            }}

        }}

    );

    </script>

    """

    return render_template_string(
        HTML,
        page="dashboard",
        content=content
    )


# =========================================================
# ISSUE DETECTION
# =========================================================

@app.route("/issues")
def issue_detection():

    rows = ""

    if not issues.empty and ISSUE_COLUMN:

        sorted_issues = issues.copy()

        if "silent_issue_score" in sorted_issues.columns:

            sorted_issues = sorted_issues.sort_values(
                "silent_issue_score",
                ascending=False
            )


        for _, row in sorted_issues.iterrows():

            high_cases = number(
                row.get(
                    "high_severity_cases",
                    0
                )
            )

            if high_cases > 0:
                severity = "High"
                badge = "high"

            elif number(
                row.get(
                    "high_confidence_cases",
                    0
                )
            ) > 0:

                severity = "Medium"
                badge = "medium"

            else:

                severity = "Low"
                badge = "low"


            rows += f"""

            <tr>

                <td>
                    <strong>
                        {row.get(
                            ISSUE_COLUMN,
                            "Unknown"
                        )}
                    </strong>
                </td>

                <td>
                    {number(
                        row.get("frequency", 0)
                    )}
                </td>

                <td>
                    {decimal(
                        row.get(
                            "average_similarity",
                            0
                        )
                    ):.3f}
                </td>

                <td>
                    {number(
                        row.get(
                            "high_confidence_cases",
                            0
                        )
                    )}
                </td>

                <td>
                    <span class="badge {badge}">
                        {severity}
                    </span>
                </td>

                <td>

                    <strong>
                        {number(
                            row.get(
                                "silent_issue_score",
                                0
                            )
                        )}
                    </strong>

                    /100

                </td>

            </tr>

            """


    if not rows:

        rows = """
        <tr>
            <td colspan="6">
                <div class="empty">
                    No issue data available.
                </div>
            </td>
        </tr>
        """


    content = f"""

    <div class="header">

        <h1>Issue Detection</h1>

        <p>
            AI/NLP analysis of student experiences and
            hidden campus problems.
        </p>

    </div>


    <div class="cards">

        <div class="card">

            <div class="card-title">
                DETECTED ISSUES
            </div>

            <div class="card-value">
                {get_total_issues()}
            </div>

            <div class="card-info">
                Unique issue categories
            </div>

        </div>


        <div class="card">

            <div class="card-title">
                HIGH SEVERITY CASES
            </div>

            <div class="card-value">
                {get_high_severity()}
            </div>

            <div class="card-info">
                Require attention
            </div>

        </div>


        <div class="card">

            <div class="card-title">
                AVG SCORE
            </div>

            <div class="card-value">
                {get_average_score()}
            </div>

            <div class="card-info">
                Silent issue indicator
            </div>

        </div>


        <div class="card">

            <div class="card-title">
                TOP ISSUE
            </div>

            <div style="
                font-size:17px;
                font-weight:bold;
            ">
                {get_top_issue()}
            </div>

            <div class="card-info">
                Highest priority
            </div>

        </div>

    </div>


    <div class="panel">

        <h2>Detected Campus Issues</h2>

        <div class="panel-description">

            The system groups student experiences into recurring
            campus issues and evaluates their importance.

        </div>


        <div class="table-wrap">

            <table>

                <thead>

                    <tr>

                        <th>Issue</th>
                        <th>Frequency</th>
                        <th>Similarity</th>
                        <th>High Confidence</th>
                        <th>Severity</th>
                        <th>Silent Score</th>

                    </tr>

                </thead>

                <tbody>

                    {rows}

                </tbody>

            </table>

        </div>

    </div>

    """

    return render_template_string(
        HTML,
        page="issues",
        content=content
    )


# =========================================================
# CAMPUS PATTERNS
# =========================================================

@app.route("/patterns")
def campus_patterns():

    if feedback.empty or FEEDBACK_ISSUE_COLUMN is None:

        content = """

        <div class="header">

            <h1>Campus Patterns</h1>

            <p>
                Find where and when campus problems occur.
            </p>

        </div>

        <div class="panel">

            <div class="empty">
                No processed feedback data available.
            </div>

        </div>

        """

        return render_template_string(
            HTML,
            page="patterns",
            content=content
        )


    location_data = pd.DataFrame()
    time_data = pd.DataFrame()


    # -----------------------------------------------------
    # LOCATION
    # -----------------------------------------------------

    if "location" in feedback.columns:

        location_data = (
            feedback
            .groupby(
                [
                    FEEDBACK_ISSUE_COLUMN,
                    "location"
                ]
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


    location_html = ""

    for _, row in location_data.head(10).iterrows():

        location_html += f"""

        <tr>

            <td>
                <strong>
                    {row[FEEDBACK_ISSUE_COLUMN]}
                </strong>
            </td>

            <td>
                {row["location"]}
            </td>

            <td>
                {number(row["occurrences"])}
            </td>

        </tr>

        """


    # -----------------------------------------------------
    # TIME
    # -----------------------------------------------------

    if "time" in feedback.columns:

        time_data = (
            feedback
            .groupby(
                [
                    FEEDBACK_ISSUE_COLUMN,
                    "time"
                ]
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


    time_html = ""

    for _, row in time_data.head(10).iterrows():

        time_html += f"""

        <tr>

            <td>
                <strong>
                    {row[FEEDBACK_ISSUE_COLUMN]}
                </strong>
            </td>

            <td>
                {row["time"]}
            </td>

            <td>
                {number(row["occurrences"])}
            </td>

        </tr>

        """


    # -----------------------------------------------------
    # CHART DATA
    # -----------------------------------------------------

    location_chart_labels = []
    location_chart_values = []

    for _, row in location_data.head(8).iterrows():

        location_chart_labels.append(
            f"{row[FEEDBACK_ISSUE_COLUMN]} - {row['location']}"
        )

        location_chart_values.append(
            number(row["occurrences"])
        )


    time_chart_labels = []
    time_chart_values = []

    for _, row in time_data.head(8).iterrows():

        time_chart_labels.append(
            f"{row[FEEDBACK_ISSUE_COLUMN]} - {row['time']}"
        )

        time_chart_values.append(
            number(row["occurrences"])
        )


    location_chart_labels = json.dumps(
        location_chart_labels
    )

    location_chart_values = json.dumps(
        location_chart_values
    )

    time_chart_labels = json.dumps(
        time_chart_labels
    )

    time_chart_values = json.dumps(
        time_chart_values
    )


    most_location = (
        str(location_data.iloc[0]["location"])
        if not location_data.empty
        else "N/A"
    )

    most_time = (
        str(time_data.iloc[0]["time"])
        if not time_data.empty
        else "N/A"
    )


    content = f"""

    <div class="header">

        <h1>Campus Patterns</h1>

        <p>
            Find where and when campus problems occur.
        </p>

    </div>


    <div class="cards">

        <div class="card">

            <div class="card-title">
                TOP LOCATION
            </div>

            <div class="card-value"
                 style="font-size:21px;">
                {most_location}
            </div>

            <div class="card-info">
                Highest issue concentration
            </div>

        </div>


        <div class="card">

            <div class="card-title">
                TOP TIME
            </div>

            <div class="card-value"
                 style="font-size:21px;">
                {most_time}
            </div>

            <div class="card-info">
                Highest activity period
            </div>

        </div>

    </div>


    <div class="grid">

        <div class="panel">

            <h2>📍 Location Patterns</h2>

            <div class="panel-description">
                Areas where issues occur most frequently.
            </div>

            <div class="table-wrap">

                <table>

                    <tr>
                        <th>Issue</th>
                        <th>Location</th>
                        <th>Occurrences</th>
                    </tr>

                    {location_html}

                </table>

            </div>

        </div>


        <div class="panel">

            <h2>⏰ Time Patterns</h2>

            <div class="panel-description">
                Time periods associated with recurring issues.
            </div>

            <div class="table-wrap">

                <table>

                    <tr>
                        <th>Issue</th>
                        <th>Time</th>
                        <th>Occurrences</th>
                    </tr>

                    {time_html}

                </table>

            </div>

        </div>

    </div>


    <div class="grid">

        <div class="panel">

            <h2>Location Concentration</h2>

            <div class="panel-description">
                Most frequently reported issue-location combinations.
            </div>

            <canvas id="locationChart"></canvas>

        </div>


        <div class="panel">

            <h2>Time Concentration</h2>

            <div class="panel-description">
                Most frequently reported issue-time combinations.
            </div>

            <canvas id="timeChart"></canvas>

        </div>

    </div>


    <div class="panel">

        <h2>Pattern Interpretation</h2>

        <div class="panel-description">

            Campus Pulse combines issue frequency with location
            and time concentration to identify recurring patterns.

        </div>


        <div class="alert">

            <div class="alert-title">
                DETECTED PATTERN
            </div>

            <div class="alert-main"
                 style="font-size:20px;">

                Issues are concentrated around
                <strong>{most_location}</strong>
                during
                <strong>{most_time}</strong>.

            </div>

            <div class="alert-sub">
                This can help campus administrators focus
                investigation and resources where they are
                most likely to have an impact.
            </div>

        </div>

    </div>


    <script>

    const locationLabels = {location_chart_labels};
    const locationValues = {location_chart_values};

    new Chart(
        document.getElementById("locationChart"),
        {{

            type: "bar",

            data: {{

                labels: locationLabels,

                datasets: [{{

                    label: "Occurrences",

                    data: locationValues,

                    backgroundColor:
                        "rgba(112,103,255,0.70)",

                    borderRadius: 6

                }}]

            }},

            options: {{

                indexAxis: "y",

                responsive: true,

                plugins: {{

                    legend: {{

                        labels: {{
                            color: "#cbd0df"
                        }}

                    }}

                }},

                scales: {{

                    x: {{

                        ticks: {{
                            color: "#858da7"
                        }}

                    }},

                    y: {{

                        ticks: {{
                            color: "#858da7"
                        }}

                    }}

                }}

            }}

        }}

    );


    const timeLabels = {time_chart_labels};
    const timeValues = {time_chart_values};


    new Chart(
        document.getElementById("timeChart"),
        {{

            type: "bar",

            data: {{

                labels: timeLabels,

                datasets: [{{

                    label: "Occurrences",

                    data: timeValues,

                    backgroundColor:
                        "rgba(37,211,169,0.60)",

                    borderRadius: 6

                }}]

            }},

            options: {{

                responsive: true,

                plugins: {{

                    legend: {{

                        labels: {{
                            color: "#cbd0df"
                        }}

                    }}

                }},

                scales: {{

                    x: {{

                        ticks: {{
                            color: "#858da7"
                        }}

                    }},

                    y: {{

                        beginAtZero: true,

                        ticks: {{
                            color: "#858da7"
                        }}

                    }}

                }}

            }}

        }}

    );

    </script>

    """

    return render_template_string(
        HTML,
        page="patterns",
        content=content
    )


# =========================================================
# EARLY WARNINGS
# =========================================================

@app.route("/warnings")
def early_warnings():

    warning_rows = ""

    critical = 0
    watch = 0
    stable = 0


    if not issues.empty and ISSUE_COLUMN:

        sorted_data = issues.copy()

        if "silent_issue_score" in sorted_data.columns:

            sorted_data = sorted_data.sort_values(
                "silent_issue_score",
                ascending=False
            )


        for _, row in sorted_data.iterrows():

            score = number(
                row.get(
                    "silent_issue_score",
                    0
                )
            )


            if score >= 70:

                level = "Critical"
                badge = "high"
                critical += 1
                action = "Immediate investigation recommended"

            elif score >= 50:

                level = "Watch"
                badge = "medium"
                watch += 1
                action = "Monitor and investigate trend"

            else:

                level = "Stable"
                badge = "low"
                stable += 1
                action = "No immediate action"


            warning_rows += f"""

            <tr>

                <td>
                    <strong>
                        {row[ISSUE_COLUMN]}
                    </strong>
                </td>

                <td>
                    {score}/100
                </td>

                <td>

                    <span class="badge {badge}">
                        {level}
                    </span>

                </td>

                <td>
                    {action}
                </td>

            </tr>

            """


    content = f"""

    <div class="header">

        <h1>Early Warnings</h1>

        <p>
            Detect issues that may require attention
            before they become major campus problems.
        </p>

    </div>


    <div class="alert">

        <div class="alert-title">
            ⚠️ EARLY WARNING SYSTEM
        </div>

        <div class="alert-main"
             style="font-size:20px;">

            Campus Risk Monitoring

        </div>

        <div class="alert-sub">

            A higher Silent Issue Score means an issue
            deserves greater attention.

        </div>

    </div>


    <div class="cards">

        <div class="card">

            <div class="card-title">
                CRITICAL
            </div>

            <div class="card-value">
                {critical}
            </div>

            <div class="card-info">
                Immediate attention
            </div>

        </div>


        <div class="card">

            <div class="card-title">
                WATCH
            </div>

            <div class="card-value">
                {watch}
            </div>

            <div class="card-info">
                Monitor closely
            </div>

        </div>


        <div class="card">

            <div class="card-title">
                STABLE
            </div>

            <div class="card-value">
                {stable}
            </div>

            <div class="card-info">
                No immediate concern
            </div>

        </div>


        <div class="card">

            <div class="card-title">
                TOP WARNING
            </div>

            <div style="
                font-size:17px;
                font-weight:bold;
            ">
                {get_top_issue()}
            </div>

            <div class="card-info">
                Highest risk score
            </div>

        </div>

    </div>


    <div class="panel">

        <h2>Warning Status</h2>

        <div class="panel-description">

            Campus issues ranked by their Silent Issue Score.

        </div>


        <div class="table-wrap">

            <table>

                <tr>

                    <th>Issue</th>
                    <th>Score</th>
                    <th>Status</th>
                    <th>Suggested Action</th>

                </tr>

                {warning_rows}

            </table>

        </div>

    </div>

    """

    return render_template_string(
        HTML,
        page="warnings",
        content=content
    )


# =========================================================
# AI COMPARISON
# =========================================================

@app.route(
    "/comparison",
    methods=["GET", "POST"]
)
def ai_comparison():

    python_issues = []


    if not issues.empty and ISSUE_COLUMN:

        python_issues = (
            issues[ISSUE_COLUMN]
            .dropna()
            .astype(str)
            .tolist()
        )


    python_issues = list(
        dict.fromkeys(python_issues)
    )


    ai_response = ""
    comparison_result = None


    # -----------------------------------------------------
    # HANDLE AI RESPONSE
    # -----------------------------------------------------

    if request.method == "POST":

        ai_response = request.form.get(
            "ai_response",
            ""
        ).strip()


        ai_detected = []

        response_lower = ai_response.lower()


        for issue_name in python_issues:

            if issue_name.lower() in response_lower:

                ai_detected.append(issue_name)


        common_issues = list(
            set(python_issues) &
            set(ai_detected)
        )


        python_only = list(
            set(python_issues) -
            set(ai_detected)
        )


        all_known_issues = [

            "Internet Connectivity",
            "Assignment Clarity",
            "Projector Problem",
            "Canteen Seating",
            "Library Noise",
            "Classroom Seating",
            "Water Availability",
            "Canteen Service",
            "Student Portal",
            "Classroom Overcrowding",
            "Food Quality",
            "Parking",
            "Cleanliness",
            "Electricity",
            "Security"

        ]


        ai_only = []


        for issue_name in all_known_issues:

            if issue_name.lower() in response_lower:

                if issue_name not in python_issues:

                    ai_only.append(issue_name)


        union_count = len(
            set(python_issues) |
            set(ai_detected)
        )


        if union_count > 0:

            agreement = round(
                (
                    len(common_issues)
                    / union_count
                ) * 100,
                1
            )

        else:

            agreement = 0


        comparison_result = {

            "common": sorted(common_issues),

            "python_only": sorted(
                python_only
            ),

            "ai_only": sorted(
                ai_only
            ),

            "agreement": agreement,

            "ai_detected": sorted(
                ai_detected
            )

        }


    # -----------------------------------------------------
    # BUILD FEEDBACK PROMPT
    # -----------------------------------------------------

    feedback_text = ""


    if not feedback.empty:

        if "feedback" in feedback.columns:

            feedback_text = "\n".join(

                f"{i + 1}. {str(text)}"

                for i, text in enumerate(
                    feedback["feedback"]
                    .dropna()
                    .tolist()
                )

            )


    ai_prompt = f"""
You are analyzing student experiences from a college campus.

Your task is to discover hidden and recurring campus problems.

IMPORTANT:
Do not only look for formal complaints.
Students may describe problems indirectly.

Analyze the following student experiences:

{feedback_text}

For every important issue, provide:

1. Issue name
2. Number of students mentioning it
3. Severity: Low / Medium / High
4. Main location
5. Main time period
6. Possible impact
7. Possible root cause
8. Recommended action

Also identify any hidden or emerging problem that may not be obvious.

Finally provide a short list titled:

DETECTED ISSUES

Use simple issue names such as:

Internet Connectivity
Assignment Clarity
Projector Problem
Canteen Seating
Library Noise
Classroom Seating
Water Availability
Canteen Service

Do not invent evidence that is not present in the feedback.
"""


    # -----------------------------------------------------
    # RESULT HTML
    # -----------------------------------------------------

    result_html = ""


    if comparison_result is not None:

        common_html = ""

        if comparison_result["common"]:

            for issue_name in comparison_result["common"]:

                common_html += f"""
                <div class="result-item success">
                    ✓ {issue_name}
                </div>
                """

        else:

            common_html = """
            <div class="empty">
                No common issues detected.
            </div>
            """


        python_only_html = ""

        if comparison_result["python_only"]:

            for issue_name in comparison_result["python_only"]:

                python_only_html += f"""
                <div class="result-item warning">
                    🐍 {issue_name}
                </div>
                """

        else:

            python_only_html = """
            <div class="empty">
                None
            </div>
            """


        ai_only_html = ""

        if comparison_result["ai_only"]:

            for issue_name in comparison_result["ai_only"]:

                ai_only_html += f"""
                <div class="result-item ai">
                    ✦ {issue_name}
                </div>
                """

        else:

            ai_only_html = """
            <div class="empty">
                None
            </div>
            """


        result_html = f"""

        <div class="panel">

            <h2>Comparison Results</h2>

            <div class="panel-description">

                Comparison between your Python NLP system
                and the Generative AI response.

            </div>


            <div class="cards">

                <div class="card">

                    <div class="card-title">
                        AGREEMENT SCORE
                    </div>

                    <div class="card-value">
                        {comparison_result["agreement"]}%
                    </div>

                    <div class="card-info">
                        Agreement between approaches
                    </div>

                </div>


                <div class="card">

                    <div class="card-title">
                        PYTHON ISSUES
                    </div>

                    <div class="card-value">
                        {len(python_issues)}
                    </div>

                    <div class="card-info">
                        Detected by Python
                    </div>

                </div>


                <div class="card">

                    <div class="card-title">
                        AI ISSUES
                    </div>

                    <div class="card-value">
                        {len(
                            comparison_result[
                                "ai_detected"
                            ]
                        )}
                    </div>

                    <div class="card-info">
                        Detected in AI response
                    </div>

                </div>

            </div>

        </div>


        <div class="grid">

            <div class="panel">

                <h2>✓ Common Issues</h2>

                <div class="panel-description">
                    Detected by both approaches.
                </div>

                {common_html}

            </div>


            <div class="panel">

                <h2>🐍 Python Only</h2>

                <div class="panel-description">
                    Found by Python but not identified
                    in the AI response.
                </div>

                {python_only_html}

            </div>

        </div>


        <div class="panel">

            <h2>✦ AI Only</h2>

            <div class="panel-description">
                Issues identified by AI that were not
                detected by the Python system.
            </div>

            {ai_only_html}

        </div>

        """


    # -----------------------------------------------------
    # PYTHON ISSUE CARDS
    # -----------------------------------------------------

    python_cards = ""


    for issue_name in python_issues:

        python_cards += f"""

        <div class="card">

            <div class="card-title">
                DETECTED ISSUE
            </div>

            <div style="
                font-size:17px;
                font-weight:bold;
                margin-top:7px;
            ">
                {issue_name}
            </div>

        </div>

        """


    content = f"""

    <div class="header">

        <h1>AI Comparison</h1>

        <p>
            Compare traditional Python NLP with
            Generative AI analysis.
        </p>

    </div>


    <div class="alert">

        <div class="alert-title">
            🧠 COMPARATIVE AI ANALYSIS
        </div>

        <div class="alert-main"
             style="font-size:20px;">

            Python NLP vs Generative AI

        </div>

        <div class="alert-sub">

            Analyze the same student experiences using
            two different approaches and compare their findings.

        </div>

    </div>


    <!-- PYTHON RESULTS -->

    <div class="panel">

        <h2>🐍 Python NLP Results</h2>

        <div class="panel-description">

            These are the issues currently detected by
            your Campus Pulse Python pipeline.

        </div>


        <div class="cards">

            {python_cards}

        </div>

    </div>


    <!-- AI PROMPT -->

    <div class="panel">

        <h2>🤖 Step 1: Generate AI Analysis</h2>

        <div class="panel-description">

            Copy the prompt below and paste it into
            ChatGPT or Gemini. Then copy the complete
            AI response and paste it into Step 2.

        </div>


        <textarea
            id="aiPrompt"
            readonly
            style="
                min-height:300px;
                font-family:monospace;
                font-size:12px;
            "
        >{ai_prompt}</textarea>


        <button
            onclick="copyPrompt()"
            class="btn"
            style="margin-top:14px;"
        >
            📋 Copy AI Prompt
        </button>


        <span
            id="copyMessage"
            style="
                margin-left:12px;
                color:#65db9a;
                font-size:12px;
            "
        ></span>

    </div>


    <!-- AI RESPONSE -->

    <div class="panel">

        <h2>🤖 Step 2: Paste AI Response</h2>

        <div class="panel-description">

            Paste the complete response from ChatGPT
            or Gemini below.

        </div>


        <form method="POST">

            <textarea
                name="ai_response"
                placeholder="Paste the Generative AI response here..."
                style="min-height:280px;"
            >{ai_response}</textarea>


            <button
                type="submit"
                class="btn"
                style="margin-top:14px;"
            >
                🔍 Compare Python vs AI
            </button>

        </form>

    </div>


    {result_html}


    <div class="panel">

        <h2>What This Comparison Shows</h2>

        <div class="panel-description">

            This module demonstrates how a lightweight local
            NLP system can be compared with Generative AI.
            The comparison helps evaluate agreement,
            differences and potentially hidden issues.

        </div>


        <div class="grid">

            <div class="card">

                <div class="card-title">
                    PYTHON NLP
                </div>

                <div style="
                    font-size:15px;
                    font-weight:bold;
                    margin-bottom:8px;
                ">
                    Fast & Explainable
                </div>

                <div class="card-info">
                    Runs locally with low cost and predictable rules.
                </div>

            </div>


            <div class="card">

                <div class="card-title">
                    GENERATIVE AI
                </div>

                <div style="
                    font-size:15px;
                    font-weight:bold;
                    margin-bottom:8px;
                ">
                    Context & Reasoning
                </div>

                <div class="card-info">
                    Can understand indirect descriptions and context.
                </div>

            </div>

        </div>

    </div>


    <script>

    function copyPrompt() {{

        const prompt =
            document.getElementById("aiPrompt");

        navigator.clipboard.writeText(
            prompt.value
        );

        document.getElementById(
            "copyMessage"
        ).innerText = "✓ Prompt copied!";

        setTimeout(function() {{

            document.getElementById(
                "copyMessage"
            ).innerText = "";

        }}, 2500);

    }}

    </script>

    """

    return render_template_string(
        HTML,
        page="comparison",
        content=content
    )


# =========================================================
# AUTO OPEN BROWSER
# =========================================================

def open_browser():

    time.sleep(1.5)

    webbrowser.open(
        "http://127.0.0.1:5000"
    )


# =========================================================
# START SERVER
# =========================================================

if __name__ == "__main__":

    print()
    print("======================================")
    print("        CAMPUS PULSE WEB APP")
    print("======================================")
    print()
    print("Loading Campus Pulse...")
    print()
    print("Opening browser:")
    print("http://127.0.0.1:5000")
    print()

    threading.Thread(
        target=open_browser,
        daemon=True
    ).start()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True,
        use_reloader=False
    )
    
    