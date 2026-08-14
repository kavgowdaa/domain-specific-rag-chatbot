from pathlib import Path
from pypdf import PdfReader
from docx import Document


def extract_text_from_pdf(pdf_path):
    """
    Extract text from every page of a PDF.
    """

    reader = PdfReader(pdf_path)
    documents = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text()

        if text and text.strip():
            documents.append({
                "text": text.strip(),
                "source": Path(pdf_path).name,
                "page": page_number
            })

    return documents


def extract_text_from_docx(docx_path):
    """
    Extract text from a DOCX document.
    """

    document = Document(docx_path)

    text = "\n".join(
        paragraph.text
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    )

    if text.strip():
        return [{
            "text": text.strip(),
            "source": Path(docx_path).name,
            "page": 1
        }]

    return []


def load_document(file_path):
    """
    Automatically select the correct loader
    based on the file extension.
    """

    extension = Path(file_path).suffix.lower()

    if extension == ".pdf":
        return extract_text_from_pdf(file_path)

    elif extension == ".docx":
        return extract_text_from_docx(file_path)

    else:
        raise ValueError(
            "Unsupported file type. Please upload a PDF or DOCX file."
        )