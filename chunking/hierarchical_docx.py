"""
Day 16 - DOCX Hierarchical Chunking

Input:
    data/processed/docx/canonical_document.json

Output:
    data/processed/chunks/docx/hierarchical/
        hierarchical_chunks.json

No embeddings are used.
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
    / "hierarchical_chunks.json"
)


# ============================================================
# Configuration
# ============================================================

MAX_CHUNK_WORDS = 250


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
# Sentence splitting
# ============================================================

def split_sentences(text):

    sentences = re.split(
        r"(?<=[.!?])\s+",
        text.strip()
    )

    return [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]


# ============================================================
# Create hierarchical chunks
# ============================================================

def create_chunks(document):

    source = document.get(
        "source",
        "unknown.docx"
    )

    chunks = []

    chunk_index = 0

    current_section = "Introduction"

    current_section_index = 0

    current_text = []

    current_word_count = 0

    # ========================================================
    # Helper: save current chunk
    # ========================================================

    def save_current_chunk():

        nonlocal chunk_index
        nonlocal current_text
        nonlocal current_word_count

        if not current_text:
            return

        chunk_text = "\n".join(
            current_text
        ).strip()

        if not chunk_text:
            return

        chunks.append(
            {
                "text": chunk_text,

                "metadata": {

                    "source": source,

                    "page_number": None,

                    "chunk_index":
                        chunk_index,

                    "section_heading":
                        current_section,

                    "section_index":
                        current_section_index,

                    "chunking_strategy":
                        "hierarchical",

                    "document_type":
                        "docx",

                    "word_count":
                        len(
                            chunk_text.split()
                        )
                }
            }
        )

        chunk_index += 1

        current_text = []

        current_word_count = 0

    # ========================================================
    # Process paragraphs
    # ========================================================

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

        is_heading = paragraph.get(
            "is_heading",
            False
        )

        paragraph_index = paragraph.get(
            "paragraph_index"
        )

        # ====================================================
        # New section
        # ====================================================

        if is_heading:

            # Save previous section chunk
            save_current_chunk()

            current_section = text

            current_section_index += 1

            continue

        # ====================================================
        # Split paragraph into sentences
        # ====================================================

        sentences = split_sentences(
            text
        )

        if not sentences:
            continue

        for sentence in sentences:

            sentence_words = len(
                sentence.split()
            )

            # ------------------------------------------------
            # If adding this sentence exceeds limit,
            # save the current hierarchical chunk.
            # ------------------------------------------------

            if (
                current_word_count
                + sentence_words
                > MAX_CHUNK_WORDS
            ):

                save_current_chunk()

            # ------------------------------------------------
            # Add sentence to current section
            # ------------------------------------------------

            current_text.append(
                sentence
            )

            current_word_count += (
                sentence_words
            )

    # ========================================================
    # Save final chunk
    # ========================================================

    save_current_chunk()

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
        "Hierarchical chunks saved to:"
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
    print("DOCX HIERARCHICAL CHUNKING")
    print("=" * 70)

    print(
        f"Total chunks: {len(chunks)}"
    )

    # --------------------------------------------------------
    # Source verification
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # Section verification
    # --------------------------------------------------------

    missing_sections = sum(
        1
        for chunk in chunks
        if not chunk["metadata"].get(
            "section_heading"
        )
    )

    print(
        f"Missing section headings: "
        f"{missing_sections}"
    )

    # --------------------------------------------------------
    # Chunk index verification
    # --------------------------------------------------------

    indexes = [
        chunk["metadata"]["chunk_index"]
        for chunk in chunks
    ]

    duplicate_indexes = (
        len(indexes)
        != len(set(indexes))
    )

    print(
        f"Duplicate chunk indexes: "
        f"{duplicate_indexes}"
    )

    # --------------------------------------------------------
    # Display first chunk
    # --------------------------------------------------------

    if chunks:

        print()
        print("-" * 70)
        print("FIRST HIERARCHICAL CHUNK")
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
    print("DAY 16 - DOCX HIERARCHICAL CHUNKING")
    print("=" * 70)

    print(
        f"\nInput:\n{INPUT_FILE}"
    )

    print(
        f"\nMaximum words per chunk: "
        f"{MAX_CHUNK_WORDS}"
    )

    print(
        "\nEmbedding model: NONE"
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
    print("HIERARCHICAL CHUNKING COMPLETE")
    print("=" * 70)


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    main()