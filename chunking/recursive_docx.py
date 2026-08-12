"""
Day 16 - DOCX Recursive Chunking

Input:
    data/processed/docx/canonical_document.json

Output:
    data/processed/chunks/docx/recursive/recursive_chunks.json

No embeddings are used.
"""

from pathlib import Path
import json

from langchain_text_splitters import (
    RecursiveCharacterTextSplitter
)


# ============================================================
# Paths
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "docx"
    / "canonical_document.json"
)

OUTPUT_DIR = (
    BASE_DIR
    / "data"
    / "processed"
    / "chunks"
    / "docx_chunking"
)

OUTPUT_FILE = (
    OUTPUT_DIR
    / "recursive_chunks.json"
)


# ============================================================
# Configuration
# ============================================================

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 100


# ============================================================
# Load document
# ============================================================

def load_document():

    if not INPUT_FILE.exists():

        raise FileNotFoundError(
            f"Processed DOCX not found:\n{INPUT_FILE}"
        )

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


# ============================================================
# Create recursive chunks
# ============================================================

def create_chunks(document):

    source = document.get(
        "source",
        "unknown.docx"
    )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,

        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            ""
        ]
    )

    chunks = []

    chunk_index = 0

    # --------------------------------------------------------
    # Process paragraphs
    # --------------------------------------------------------

    for paragraph in document.get(
        "paragraphs",
        []
    ):

        text = paragraph.get(
            "text",
            ""
        ).strip()

        if not text:
            continue

        paragraph_index = paragraph.get(
            "paragraph_index"
        )

        is_heading = paragraph.get(
            "is_heading",
            False
        )

        section_heading = (
            text
            if is_heading
            else None
        )

        # ----------------------------------------------------
        # Recursive splitting
        # ----------------------------------------------------

        split_texts = splitter.split_text(
            text
        )

        for chunk_text in split_texts:

            chunks.append(
                {
                    "text": chunk_text,

                    "metadata": {

                        "source": source,

                        "page_number": None,

                        "paragraph_index":
                            paragraph_index,

                        "section_heading":
                            section_heading,

                        "chunk_index":
                            chunk_index,

                        "chunking_strategy":
                            "recursive",

                        "document_type":
                            "docx",

                        "character_count":
                            len(chunk_text),

                        "word_count":
                            len(
                                chunk_text.split()
                            )
                    }
                }
            )

            chunk_index += 1

    return chunks


# ============================================================
# Save
# ============================================================

def save_chunks(chunks):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            chunks,
            file,
            indent=4,
            ensure_ascii=False
        )

    print()
    print(
        "Recursive chunks saved to:"
    )

    print(
        OUTPUT_FILE
    )


# ============================================================
# Verify
# ============================================================

def verify_chunks(chunks):

    print()
    print("=" * 70)
    print("DOCX RECURSIVE CHUNKING")
    print("=" * 70)

    print(
        f"Total chunks: {len(chunks)}"
    )

    missing_source = sum(
        1
        for chunk in chunks
        if not chunk["metadata"].get(
            "source"
        )
    )

    missing_paragraph = sum(
        1
        for chunk in chunks
        if chunk["metadata"].get(
            "paragraph_index"
        ) is None
    )

    print(
        f"Missing source references: "
        f"{missing_source}"
    )

    print(
        f"Missing paragraph references: "
        f"{missing_paragraph}"
    )

    if chunks:

        print()
        print("-" * 70)
        print("FIRST RECURSIVE CHUNK")
        print("-" * 70)

        print(
            chunks[0]["text"]
        )

        print()
        print("Metadata:")

        print(
            json.dumps(
                chunks[0]["metadata"],
                indent=4,
                ensure_ascii=False
            )
        )


# ============================================================
# Main
# ============================================================

def main():

    print()
    print("=" * 70)
    print("DAY 16 - DOCX RECURSIVE CHUNKING")
    print("=" * 70)

    print(
        f"\nInput:\n{INPUT_FILE}"
    )

    print(
        f"\nChunk size: {CHUNK_SIZE} characters"
    )

    print(
        f"Overlap: {CHUNK_OVERLAP} characters"
    )

    document = load_document()

    chunks = create_chunks(
        document
    )

    save_chunks(
        chunks
    )

    verify_chunks(
        chunks
    )

    print()
    print("=" * 70)
    print("RECURSIVE CHUNKING COMPLETE")
    print("=" * 70)


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    main()