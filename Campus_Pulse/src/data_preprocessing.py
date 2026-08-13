import pandas as pd


def load_data(file_path):
    """Load student feedback from CSV."""
    df = pd.read_csv(file_path)

    df["feedback"] = (
        df["feedback"]
        .astype(str)
        .str.strip()
    )

    return df


def clean_text(text):
    """Basic text cleaning."""
    text = str(text).lower()
    text = " ".join(text.split())
    return text


def preprocess_data(df):
    """Clean feedback text."""
    df = df.copy()
    df["clean_feedback"] = df["feedback"].apply(clean_text)

    return df