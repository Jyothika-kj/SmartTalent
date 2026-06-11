import re


def clean_resume_text(text: str) -> str:
    if not text:
        return ""

    text = text.replace("\x00", " ")

    # Remove extra spaces
    text = re.sub(r"[ \t]+", " ", text)

    # Normalize new lines
    text = re.sub(r"\n+", "\n", text)

    # Remove leading/trailing spaces
    text = text.strip()

    return text


def normalize_text_for_matching(text: str) -> str:
    if not text:
        return ""

    text = text.lower()
    text = re.sub(r"[^a-z0-9+#.\s]", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()