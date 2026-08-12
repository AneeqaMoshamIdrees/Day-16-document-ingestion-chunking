"""
Day 16 - DOCX Fixed-Size Chunking

Input:
    data/processed/docx/canonical_document.json

Output:
    data/processed/chunks/docx/fixed_size/fixed_size_chunks.json
"""

from pathlib import Path
import json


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
    / "fixed_size_chunks.json"
)


# ============================================================
# Configuration
# ============================================================

CHUNK_SIZE = 1000
OVERLAP = 100


# ============================================================
# Load DOCX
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
# Create fixed-size chunks
# ============================================================

def create_chunks(document):

    source = document.get(
        "source",
        "unknown.docx"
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

        # ----------------------------------------------------
        # Character-based chunks
        # ----------------------------------------------------

        start = 0

        while start < len(text):

            end = start + CHUNK_SIZE

            chunk_text = text[start:end]

            chunks.append(
                {
                    "text": chunk_text,

                    "metadata": {
                        "source": source,

                        "page_number": None,

                        "chunk_index":
                            chunk_index,

                        "paragraph_index":
                            paragraph.get(
                                "paragraph_index"
                            ),

                        "section_heading":
                            (
                                text
                                if paragraph.get(
                                    "is_heading"
                                )
                                else None
                            ),

                        "chunking_strategy":
                            "fixed_size",

                        "document_type":
                            "docx"
                    }
                }
            )

            chunk_index += 1

            # ------------------------------------------------
            # Move forward while keeping overlap
            # ------------------------------------------------

            start += (
                CHUNK_SIZE - OVERLAP
            )

    return chunks


# ============================================================
# Save chunks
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
        f"Chunks saved to:\n{OUTPUT_FILE}"
    )


# ============================================================
# Verify metadata
# ============================================================

def verify(chunks):

    print()
    print("=" * 70)
    print("DOCX FIXED-SIZE CHUNKING")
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

    print(
        f"Missing source references: "
        f"{missing_source}"
    )

    if chunks:

        print()
        print("-" * 70)
        print("FIRST CHUNK")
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

    document = load_document()

    chunks = create_chunks(
        document
    )

    save_chunks(
        chunks
    )

    verify(
        chunks
    )


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    main()