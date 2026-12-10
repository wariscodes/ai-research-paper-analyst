
from io import BytesIO

from pypdf import PdfReader


MAX_TEXT_CHARS = 45_000


def extract_pdf(pdf_bytes: bytes) -> tuple[str, int]:
    reader = PdfReader(BytesIO(pdf_bytes))

    page_texts = []

    for page in reader.pages:
        page_texts.append(page.extract_text() or "")

    full_text = " ".join(" ".join(page_texts).split())

    if len(full_text) < 50:
        raise ValueError(
            "PDF se readable text nahi mila. "
            "Filhaal text-based PDF upload karo."
        )

    return full_text[:MAX_TEXT_CHARS], len(reader.pages)
