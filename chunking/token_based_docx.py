"""
Day 16 - DOCX Token-Based Chunking

Input:
    data/processed/docx/canonical_document.json

Output:
    data/processed/chunks/docx/token_based/
        token_based_chunks.json

Uses tiktoken to split DOCX text according to
token count rather than character count.

No embeddings are used here.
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
    / "token_based_chunks.json"
)


# ============================================================
# Configuration
# ============================================================

MAX_TOKENS = 200

OVERLAP_TOKENS = 30


# ============================================================
# Tokenizer
# ============================================================

def get_tokenizer():

    return tiktoken.get_encoding(
        "cl100k_base"
    )


# ============================================================
# Load processed DOCX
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
# Token-based chunking
# ============================================================

def create_chunks(document, tokenizer):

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

        paragraph_index = paragraph.get(
            "paragraph_index"
        )

        is_heading = paragraph.get(
            "is_heading",
            False
        )

        # ----------------------------------------------------
        # Convert text to tokens
        # ----------------------------------------------------

        tokens = tokenizer.encode(
            text
        )

        if not tokens:
            continue

        # ----------------------------------------------------
        # Split tokens
        # ----------------------------------------------------

        start = 0

        while start < len(tokens):

            end = start + MAX_TOKENS

            chunk_tokens = tokens[
                start:end
            ]

            chunk_text = tokenizer.decode(
                chunk_tokens
            ).strip()

            if chunk_text:

                chunks.append(
                    {
                        "text": chunk_text,

                        "metadata": {

                            "source": source,

                            "page_number": None,

                            "paragraph_index":
                                paragraph_index,

                            "section_heading":
                                (
                                    text
                                    if is_heading
                                    else None
                                ),

                            "chunk_index":
                                chunk_index,

                            "chunking_strategy":
                                "token_based",

                            "document_type":
                                "docx",

                            "token_count":
                                len(
                                    chunk_tokens
                                )
                        }
                    }
                )

                chunk_index += 1

            # ------------------------------------------------
            # Move forward while maintaining overlap
            # ------------------------------------------------

            step = (
                MAX_TOKENS
                - OVERLAP_TOKENS
            )

            if step <= 0:
                raise ValueError(
                    "OVERLAP_TOKENS must be "
                    "smaller than MAX_TOKENS."
                )

            start += step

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
        "Token-based chunks saved to:"
    )

    print(
        OUTPUT_FILE
    )


# ============================================================
# Verify chunks
# ============================================================

def verify_chunks(chunks):

    print()
    print("=" * 70)
    print("DOCX TOKEN-BASED CHUNKING")
    print("=" * 70)

    print(
        f"Total chunks: {len(chunks)}"
    )

    missing_source = 0
    invalid_token_count = 0

    for chunk in chunks:

        metadata = chunk["metadata"]

        if not metadata.get("source"):
            missing_source += 1

        if metadata.get(
            "token_count",
            0
        ) <= 0:

            invalid_token_count += 1

    print(
        f"Missing source references: "
        f"{missing_source}"
    )

    print(
        f"Invalid token counts: "
        f"{invalid_token_count}"
    )

    # --------------------------------------------------------
    # Token statistics
    # --------------------------------------------------------

    if chunks:

        token_counts = [
            chunk["metadata"]["token_count"]
            for chunk in chunks
        ]

        print(
            f"Maximum tokens: "
            f"{max(token_counts)}"
        )

        print(
            f"Minimum tokens: "
            f"{min(token_counts)}"
        )

        print(
            f"Average tokens: "
            f"{sum(token_counts) / len(token_counts):.2f}"
        )

        # ----------------------------------------------------
        # First chunk
        # ----------------------------------------------------

        print()
        print("-" * 70)
        print("FIRST TOKEN-BASED CHUNK")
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
    print("DAY 16 - DOCX TOKEN-BASED CHUNKING")
    print("=" * 70)

    print()
    print(
        f"Input:\n{INPUT_FILE}"
    )

    print(
        f"\nMaximum tokens: {MAX_TOKENS}"
    )

    print(
        f"Overlap tokens: {OVERLAP_TOKENS}"
    )

    document = load_document()

    tokenizer = get_tokenizer()

    chunks = create_chunks(
        document,
        tokenizer
    )

    save_chunks(
        chunks
    )

    verify_chunks(
        chunks
    )

    print()
    print("=" * 70)
    print("TOKEN-BASED CHUNKING COMPLETE")
    print("=" * 70)


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    main()