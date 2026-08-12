"""
Day 16 - Fixed-Size Chunking

Input:
    data/processed/pdf/canonical_pages.json

Output:
    data/processed/chunks/fixed_size_chunks.json

Purpose:
    Split extracted PDF text into fixed-size chunks while
    preserving source and page metadata.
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
    / "pdf"
    / "canonical_pages.json"
)

OUTPUT_DIR = (
    BASE_DIR
    / "data"
    / "processed"
    / "chunks"
    / "pdf_chunking"
)

OUTPUT_FILE = (
    OUTPUT_DIR
    / "fixed_size_chunks.json"
)


# ============================================================
# Chunk Configuration
# ============================================================

CHUNK_SIZE = 1000

CHUNK_OVERLAP = 200


# ============================================================
# Load processed pages
# ============================================================

def load_pages():

    if not INPUT_FILE.exists():

        raise FileNotFoundError(
            f"Processed PDF file not found:\n{INPUT_FILE}"
        )

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


# ============================================================
# Fixed-size chunking
# ============================================================

def create_chunks(pages):

    chunks = []

    global_chunk_index = 0

    for page in pages:

        text = page.get("text", "")

        if not text.strip():
            continue

        source = page.get(
            "source",
            "unknown"
        )

        page_number = page.get(
            "page",
            None
        )

        # ----------------------------------------------------
        # Start position
        # ----------------------------------------------------

        start = 0

        text_length = len(text)

        while start < text_length:

            # ------------------------------------------------
            # End position
            # ------------------------------------------------

            end = min(
                start + CHUNK_SIZE,
                text_length
            )

            chunk_text = text[
                start:end
            ].strip()

            if chunk_text:

                chunk = {

                    "text": chunk_text,

                    "metadata": {

                        "source": source,

                        "page_number":
                            page_number,

                        "chunk_index":
                            global_chunk_index,

                        # Section heading is not yet extracted
                        # by our current PDF ingestion pipeline.
                        "section_heading":
                            None,

                        "chunking_strategy":
                            "fixed_size",

                        "chunk_size":
                            CHUNK_SIZE,

                        "chunk_overlap":
                            CHUNK_OVERLAP
                    }
                }

                chunks.append(chunk)

                global_chunk_index += 1

            # ------------------------------------------------
            # Last chunk
            # ------------------------------------------------

            if end >= text_length:
                break

            # ------------------------------------------------
            # Move forward while keeping overlap
            # ------------------------------------------------

            start = end - CHUNK_OVERLAP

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

    print(
        f"Saved chunks to:\n{OUTPUT_FILE}"
    )


# ============================================================
# Verification
# ============================================================

def verify_chunks(chunks):

    print()
    print("=" * 70)
    print("CHUNK VERIFICATION")
    print("=" * 70)

    print(
        f"Total chunks: {len(chunks)}"
    )

    if not chunks:
        print("No chunks generated.")
        return

    missing_source = 0
    missing_page = 0

    for chunk in chunks:

        metadata = chunk["metadata"]

        if not metadata.get("source"):
            missing_source += 1

        if metadata.get("page_number") is None:
            missing_page += 1

    print(
        f"Missing source references: {missing_source}"
    )

    print(
        f"Missing page numbers: {missing_page}"
    )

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

    print()
    print("=" * 70)
    print("DAY 16 - FIXED-SIZE CHUNKING")
    print("=" * 70)

    print()
    print(
        f"Input:\n{INPUT_FILE}"
    )

    print()
    print(
        f"Chunk size: {CHUNK_SIZE} characters"
    )

    print(
        f"Chunk overlap: {CHUNK_OVERLAP} characters"
    )

    # --------------------------------------------------------
    # Load processed PDF
    # --------------------------------------------------------

    pages = load_pages()

    print()
    print(
        f"Loaded {len(pages)} processed pages."
    )

    # --------------------------------------------------------
    # Create chunks
    # --------------------------------------------------------

    chunks = create_chunks(
        pages
    )

    # --------------------------------------------------------
    # Save
    # --------------------------------------------------------

    save_chunks(
        chunks
    )

    # --------------------------------------------------------
    # Verify
    # --------------------------------------------------------

    verify_chunks(
        chunks
    )

    print()
    print("=" * 70)
    print("FIXED-SIZE CHUNKING COMPLETE")
    print("=" * 70)


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    main()