import fitz
import re


def extract_sections(pdf_path):

    doc = fitz.open(pdf_path)

    full_text = ""

    for page in doc:
        full_text += page.get_text()

    pattern = r"(\d+\.\d+\s.*?)(?=\n\d+\.\d+\s|\Z)"

    matches = re.findall(pattern, full_text, re.DOTALL)

    sections = []

    for idx, match in enumerate(matches):

        cleaned = match.strip()

        title = cleaned.split("\n")[0]

        sections.append({
            "id": idx + 1,
            "title": title,
            "content": cleaned
        })

    return sections