"""
Day 16 - Semantic Chunking

Semantic chunking groups related paragraphs together while
trying to avoid breaking a topic unnecessarily.

This implementation intentionally does NOT use embeddings.

Input:
    data/processed/pdf/canonical_pages.json

Output:
    data/processed/chunks/pdf/semantic/semantic_chunks.json
"""

from pathlib import Path
import json
import re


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

OUTPUT_FILE = OUTPUT_DIR / "semantic_chunks.json"


# ============================================================
# Configuration
# ============================================================

# Maximum approximate number of words in one semantic chunk.
MAX_WORDS = 250

# Minimum number of words before we consider creating
# a semantic boundary.
MIN_WORDS = 80


# ============================================================
# Load processed pages
# ============================================================

def load_pages():

    if not INPUT_FILE.exists():

        raise FileNotFoundError(
            f"Processed file not found:\n{INPUT_FILE}"
        )

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


# ============================================================
# Clean text
# ============================================================

def clean_text(text):

    # Normalize whitespace
    text = re.sub(
        r"[ \t]+",
        " ",
        text
    )

    # Normalize excessive blank lines
    text = re.sub(
        r"\n{3,}",
        "\n\n",
        text
    )

    return text.strip()


# ============================================================
# Detect possible section heading
# ============================================================

def is_heading(line):

    line = line.strip()

    if not line:
        return False

    words = line.split()

    # Very long lines are unlikely to be headings.
    if len(words) > 12:
        return False

    # Numbered headings:
    #
    # 1. Introduction
    # 2.1 Supervised Learning
    #
    if re.match(
        r"^\d+(\.\d+)*[\.)]?\s+",
        line
    ):
        return True

    # Common academic heading style:
    # ALL CAPITAL LETTERS
    if (
        len(line) > 2
        and line.upper() == line
        and any(char.isalpha() for char in line)
    ):
        return True

    return False


# ============================================================
# Split page into logical blocks
# ============================================================

def split_into_blocks(text):

    text = clean_text(text)

    if not text:
        return []

    blocks = re.split(
        r"\n\s*\n",
        text
    )

    blocks = [
        block.strip()
        for block in blocks
        if block.strip()
    ]

    return blocks


# ============================================================
# Create semantic chunks
# ============================================================

def create_semantic_chunks(pages):

    chunks = []

    global_chunk_index = 0

    for page in pages:

        page_number = page.get(
            "page"
        )

        source = page.get(
            "source",
            "MACHINE LEARNING.pdf"
        )

        text = page.get(
            "text",
            ""
        )

        if not text.strip():
            continue

        blocks = split_into_blocks(text)

        current_blocks = []

        current_word_count = 0

        current_heading = None

        # ----------------------------------------------------
        # Process logical blocks
        # ----------------------------------------------------

        for block in blocks:

            lines = block.splitlines()

            first_line = lines[0].strip()

            # ------------------------------------------------
            # Heading detection
            # ------------------------------------------------

            if is_heading(first_line):

                # Save previous chunk first.
                if current_blocks:

                    chunk_text = "\n\n".join(
                        current_blocks
                    )

                    chunks.append(
                        {
                            "text": chunk_text,

                            "metadata": {
                                "source": source,
                                "page_number": page_number,
                                "chunk_index": global_chunk_index,
                                "section_heading": current_heading,
                                "chunking_strategy": "semantic",
                                "word_count": len(
                                    chunk_text.split()
                                ),
                                "character_count": len(
                                    chunk_text
                                )
                            }
                        }
                    )

                    global_chunk_index += 1

                    current_blocks = []

                    current_word_count = 0

                current_heading = first_line

                # Keep heading with the following content.
                current_blocks.append(block)

                current_word_count += len(
                    block.split()
                )

                continue

            # ------------------------------------------------
            # Current block size
            # ------------------------------------------------

            block_word_count = len(
                block.split()
            )

            # ------------------------------------------------
            # If adding this block would make the chunk
            # too large, create a boundary.
            # ------------------------------------------------

            if (
                current_blocks
                and current_word_count >= MIN_WORDS
                and current_word_count + block_word_count
                > MAX_WORDS
            ):

                chunk_text = "\n\n".join(
                    current_blocks
                )

                chunks.append(
                    {
                        "text": chunk_text,

                        "metadata": {
                            "source": source,
                            "page_number": page_number,
                            "chunk_index": global_chunk_index,
                            "section_heading": current_heading,
                            "chunking_strategy": "semantic",
                            "word_count": len(
                                chunk_text.split()
                            ),
                            "character_count": len(
                                chunk_text
                            )
                        }
                    }
                )

                global_chunk_index += 1

                current_blocks = []

                # Start next chunk with the current block.
                current_blocks.append(block)

                current_word_count = block_word_count

            else:

                # Continue the same semantic group.
                current_blocks.append(block)

                current_word_count += block_word_count

        # ----------------------------------------------------
        # Save final chunk from this page
        # ----------------------------------------------------

        if current_blocks:

            chunk_text = "\n\n".join(
                current_blocks
            )

            chunks.append(
                {
                    "text": chunk_text,

                    "metadata": {
                        "source": source,
                        "page_number": page_number,
                        "chunk_index": global_chunk_index,
                        "section_heading": current_heading,
                        "chunking_strategy": "semantic",
                        "word_count": len(
                            chunk_text.split()
                        ),
                        "character_count": len(
                            chunk_text
                        )
                    }
                }
            )

            global_chunk_index += 1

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
        f"Semantic chunks saved to:\n{OUTPUT_FILE}"
    )


# ============================================================
# Verify metadata
# ============================================================

def verify_chunks(chunks):

    print()
    print("=" * 70)
    print("SEMANTIC CHUNK VERIFICATION")
    print("=" * 70)

    print(
        f"Total chunks: {len(chunks)}"
    )

    missing_source = 0
    missing_page = 0
    missing_index = 0

    for chunk in chunks:

        metadata = chunk["metadata"]

        if not metadata.get("source"):
            missing_source += 1

        if metadata.get("page_number") is None:
            missing_page += 1

        if metadata.get("chunk_index") is None:
            missing_index += 1

    print(
        f"Missing source references: {missing_source}"
    )

    print(
        f"Missing page numbers: {missing_page}"
    )

    print(
        f"Missing chunk indexes: {missing_index}"
    )

    # --------------------------------------------------------
    # Show first chunk
    # --------------------------------------------------------

    if chunks:

        print()
        print("-" * 70)
        print("FIRST SEMANTIC CHUNK")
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
    print("DAY 16 - SEMANTIC CHUNKING")
    print("=" * 70)

    print()
    print(
        f"Input:\n{INPUT_FILE}"
    )

    print()
    print(
        f"Maximum words per semantic chunk: {MAX_WORDS}"
    )

    pages = load_pages()

    print()
    print(
        f"Loaded {len(pages)} processed pages."
    )

    chunks = create_semantic_chunks(
        pages
    )

    save_chunks(
        chunks
    )

    verify_chunks(
        chunks
    )

    print()
    print("=" * 70)
    print("SEMANTIC CHUNKING COMPLETE")
    print("=" * 70)


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    main()