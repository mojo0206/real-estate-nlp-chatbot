
import pymupdf
from pathlib import Path

DOCUMENTS_FOLDER = Path(__file__).parent / "documents"


def extract_text_from_pdf(pdf_path):
    extracted_blocks = []

    with pymupdf.open(pdf_path) as document:
        for page in document:
            blocks = page.get_text("blocks")

            for block in blocks:
                text = block[4].strip()

                if text:
                    extracted_blocks.append(text)

    return "\n\n".join(extracted_blocks)


def load_documents():
    documents = {}

    pdf_files = list(DOCUMENTS_FOLDER.glob("*.pdf"))

    if not pdf_files:
        print("No PDF files found.")
        return documents

    for pdf_file in pdf_files:
        text = extract_text_from_pdf(pdf_file)
        documents[pdf_file.stem] = text

        print(f"\nDocument: {pdf_file.name}")
        print(f"Characters extracted: {len(text)}")
        print("-" * 50)

    return documents


if __name__ == "__main__":
    loaded_documents = load_documents()

    print("\nTotal documents loaded:", len(loaded_documents))
