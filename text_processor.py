
import re
from document_reader import load_documents


# Recognise common numbered section headings in the manuals
HEADING_PATTERN = re.compile(
    r"(?=\b\d+\.\s+(?:"
    r"Posting|Registration|Account|Property|Starting|"
    r"Price|Photos|Amenities|Self|Tips|Creating|"
    r"Listing|Free|Packages|Help"
    r")\b)",
    re.IGNORECASE
)


# Identify introductory document descriptions, not website instructions
METADATA_PATTERN = re.compile(
    r"compiled.*(?:test document|learning and testing document)"
    r"|not an official downloadable manual"
    r"|complete reproduction of the website"
    r"|based on publicly accessible.*help centre information",
    re.IGNORECASE
)


def clean_text(text):
    """Clean PDF text while preserving line breaks."""

    text = text.replace("\x00", " ")
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    lines = []

    for line in text.split("\n"):
        line = re.sub(r"[ \t]+", " ", line)
        lines.append(line.strip())

    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def remove_document_metadata(text):
    """Remove introductory descriptions that are not useful knowledge."""

    sections = re.split(r"\n\s*\n", text)

    filtered_sections = []

    for section in sections:

        section = section.strip()

        if not section:
            continue

        if METADATA_PATTERN.search(section):
            print("Removed document metadata section.")
            continue

        filtered_sections.append(section)

    return "\n\n".join(filtered_sections)


def remove_non_knowledge_sections(text):
    """Remove test questions and source-reference sections."""

    patterns = [
        r"Suggested NLP Test Questions",
        r"Suggested test questions",
        r"Source material",
        r"7\. Source URLs"
    ]

    for pattern in patterns:

        text = re.split(
            pattern,
            text,
            maxsplit=1,
            flags=re.IGNORECASE
        )[0]

    return text.strip()


def split_into_sections(text):
    """Separate numbered topics and standalone headings."""

    text = HEADING_PATTERN.sub("\n\n", text)

    raw_sections = re.split(r"\n\s*\n", text)

    sections = []

    for section in raw_sections:

        section = section.strip()

        if not section:
            continue

        section = re.sub(r"\s+", " ", section)

        sections.append(section)

    return sections


def create_chunks(text, chunk_size=100, overlap=20):
    """Create manageable chunks while removing heading-only sections."""

    sections = split_into_sections(text)
    chunks = []

    for section in sections:

        words = section.split()

        if len(words) < 8:
            continue

        if len(words) <= chunk_size:
            chunks.append(section)
            continue

        heading = " ".join(words[:5])
        remaining_words = words[5:]

        start = 0

        while start < len(remaining_words):

            end = start + chunk_size - len(heading.split())

            content = remaining_words[start:end]

            if content:

                chunk = heading + " " + " ".join(content)
                chunks.append(chunk)

            if end >= len(remaining_words):
                break

            start = end - overlap

    return chunks


def process_documents():

    documents = load_documents()
    processed_documents = []

    for document_name, text in documents.items():

        cleaned_text = clean_text(text)

        # Remove non-informational document descriptions
        cleaned_text = remove_document_metadata(cleaned_text)

        # Remove test questions and source references
        cleaned_text = remove_non_knowledge_sections(cleaned_text)

        chunks = create_chunks(cleaned_text)

        for index, chunk in enumerate(chunks):

            processed_documents.append({
                "source": document_name,
                "chunk_id": index,
                "text": chunk
            })

        print(f"\nDocument: {document_name}")
        print(f"Chunks created: {len(chunks)}")

    return processed_documents


if __name__ == "__main__":

    processed = process_documents()

    print("\nTotal chunks:", len(processed))

    for chunk in processed:

        print("\nSource:", chunk["source"])
        print("Chunk ID:", chunk["chunk_id"])
        print("Content:", chunk["text"])
        print("-" * 60)
