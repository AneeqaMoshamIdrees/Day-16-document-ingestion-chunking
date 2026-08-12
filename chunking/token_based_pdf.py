"""
Day 16 - Token-Based Chunking

Input:
    data/processed/pdf/canonical_pages.json

Output:
    data/processed/chunks/pdf/token_based/token_based_chunks.json

Purpose:
    Split extracted document text according to token count
    rather than character count while preserving metadata.
"""

from pathlib import Path
import json
import tiktoken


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
    / "token_based_chunks.json"
)


# ============================================================
# Token Configuration
# ============================================================

CHUNK_SIZE = 300

CHUNK_OVERLAP = 50


# ============================================================
# Tokenizer
# ============================================================

encoding = tiktoken.get_encoding("cl100k_base")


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
# Token-Based Chunking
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
            "MACHINE LEARNING.pdf"
        )

        page_number = page.get(
            "page",
            None
        )

        # ----------------------------------------------------
        # Convert text into tokens
        # ----------------------------------------------------

        tokens = encoding.encode(text)

        start = 0

        total_tokens = len(tokens)

        # ----------------------------------------------------
        # Create chunks
        # ----------------------------------------------------

        while start < total_tokens:

            end = min(
                start + CHUNK_SIZE,
                total_tokens
            )

            chunk_tokens = tokens[
                start:end
            ]

            chunk_text = encoding.decode(
                chunk_tokens
            ).strip()

            if chunk_text:

                chunk = {

                    "text": chunk_text,

                    "metadata": {

                        "source": source,

                        "page_number":
                            page_number,

                        "chunk_index":
                            global_chunk_index,

                        "section_heading":
                            None,

                        "chunking_strategy":
                            "token_based",

                        "chunk_size":
                            CHUNK_SIZE,

                        "chunk_overlap":
                            CHUNK_OVERLAP,

                        "token_count":
                            len(chunk_tokens)
                    }
                }

                chunks.append(chunk)

                global_chunk_index += 1

            # ------------------------------------------------
            # Stop after final chunk
            # ------------------------------------------------

            if end >= total_tokens:
                break

            # ------------------------------------------------
            # Move forward with overlap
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

    print()
    print(
        f"Saved chunks to:\n{OUTPUT_FILE}"
    )


# ============================================================
# Verification
# ============================================================

def verify_chunks(chunks):

    print()
    print("=" * 70)
    print("TOKEN-BASED CHUNK VERIFICATION")
    print("=" * 70)

    print(
        f"Total chunks: {len(chunks)}"
    )

    if not chunks:

        print(
            "No chunks generated."
        )

        return

    missing_source = 0
    missing_page = 0

    invalid_token_count = 0

    for chunk in chunks:

        metadata = chunk["metadata"]

        if not metadata.get("source"):
            missing_source += 1

        if metadata.get("page_number") is None:
            missing_page += 1

        actual_token_count = len(
            encoding.encode(
                chunk["text"]
            )
        )

        if actual_token_count != metadata["token_count"]:
            invalid_token_count += 1

    print(
        f"Missing source references: "
        f"{missing_source}"
    )

    print(
        f"Missing page numbers: "
        f"{missing_page}"
    )

    print(
        f"Invalid token counts: "
        f"{invalid_token_count}"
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
    print("DAY 16 - TOKEN-BASED CHUNKING")
    print("=" * 70)

    print()
    print(
        f"Input:\n{INPUT_FILE}"
    )

    print()
    print(
        f"Chunk size: {CHUNK_SIZE} tokens"
    )

    print(
        f"Chunk overlap: {CHUNK_OVERLAP} tokens"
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
    print(
        "TOKEN-BASED CHUNKING COMPLETE"
    )
    print("=" * 70)


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    main()