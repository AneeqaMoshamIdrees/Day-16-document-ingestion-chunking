"""
Day 16 - DOCX Semantic Chunking

Chunking-stage implementation.

This version does NOT use embeddings.

It groups consecutive sentences that appear
to belong to the same local topic using
keyword overlap.

Input:
    data/processed/docx/canonical_document.json

Output:
    data/processed/chunks/docx/semantic/semantic_chunks.json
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
    / "semantic_chunks.json"
)


# ============================================================
# Configuration
# ============================================================

MIN_CHUNK_WORDS = 80
MAX_CHUNK_WORDS = 250

MIN_SHARED_WORDS = 2


# ============================================================
# Common words
# ============================================================

STOP_WORDS = {
    "the",
    "a",
    "an",
    "and",
    "or",
    "but",
    "if",
    "then",
    "than",
    "this",
    "that",
    "these",
    "those",
    "is",
    "are",
    "was",
    "were",
    "be",
    "been",
    "being",
    "to",
    "of",
    "in",
    "on",
    "for",
    "with",
    "by",
    "from",
    "as",
    "at",
    "it",
    "its",
    "into",
    "can",
    "may",
    "will",
    "would",
    "could",
    "should",
    "we",
    "you",
    "they",
    "he",
    "she",
    "his",
    "her",
    "their",
    "our",
    "your",
    "not",
    "which",
    "what",
    "when",
    "where",
    "how",
    "why",
}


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
# Extract meaningful words
# ============================================================

def get_keywords(text):

    words = re.findall(
        r"\b[a-zA-Z]{3,}\b",
        text.lower()
    )

    return {
        word
        for word in words
        if word not in STOP_WORDS
    }


# ============================================================
# Semantic similarity heuristic
# ============================================================

def shared_keywords(
    first_text,
    second_text
):

    first_words = get_keywords(
        first_text
    )

    second_words = get_keywords(
        second_text
    )

    return len(
        first_words.intersection(
            second_words
        )
    )


# ============================================================
# Create semantic chunks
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

        paragraph_index = paragraph.get(
            "paragraph_index"
        )

        is_heading = paragraph.get(
            "is_heading",
            False
        )

        # ----------------------------------------------------
        # Headings create semantic boundaries
        # ----------------------------------------------------

        if is_heading:

            chunks.append(
                {
                    "text": text,

                    "metadata": {

                        "source": source,

                        "page_number": None,

                        "paragraph_index":
                            paragraph_index,

                        "section_heading":
                            text,

                        "chunk_index":
                            chunk_index,

                        "chunking_strategy":
                            "semantic",

                        "document_type":
                            "docx"
                    }
                }
            )

            chunk_index += 1

            continue

        sentences = split_sentences(
            text
        )

        if not sentences:
            continue

        current_sentences = []

        current_word_count = 0

        # ----------------------------------------------------
        # Group related sentences
        # ----------------------------------------------------

        for sentence in sentences:

            sentence_words = len(
                sentence.split()
            )

            # First sentence
            if not current_sentences:

                current_sentences.append(
                    sentence
                )

                current_word_count = (
                    sentence_words
                )

                continue

            previous_sentence = (
                current_sentences[-1]
            )

            similarity = shared_keywords(
                previous_sentence,
                sentence
            )

            # ------------------------------------------------
            # Decide whether to keep together
            # ------------------------------------------------

            same_topic = (
                similarity
                >= MIN_SHARED_WORDS
            )

            under_limit = (
                current_word_count
                + sentence_words
                <= MAX_CHUNK_WORDS
            )

            if same_topic and under_limit:

                current_sentences.append(
                    sentence
                )

                current_word_count += (
                    sentence_words
                )

            else:

                # Save current semantic chunk
                chunk_text = " ".join(
                    current_sentences
                )

                if (
                    current_word_count
                    >= MIN_CHUNK_WORDS
                ):

                    chunks.append(
                        {
                            "text":
                                chunk_text,

                            "metadata": {

                                "source":
                                    source,

                                "page_number":
                                    None,

                                "paragraph_index":
                                    paragraph_index,

                                "section_heading":
                                    None,

                                "chunk_index":
                                    chunk_index,

                                "chunking_strategy":
                                    "semantic",

                                "document_type":
                                    "docx",

                                "word_count":
                                    current_word_count
                            }
                        }
                    )

                    chunk_index += 1

                # Start a new chunk
                current_sentences = [
                    sentence
                ]

                current_word_count = (
                    sentence_words
                )

        # ----------------------------------------------------
        # Save remaining sentences
        # ----------------------------------------------------

        if current_sentences:

            chunk_text = " ".join(
                current_sentences
            )

            chunks.append(
                {
                    "text":
                        chunk_text,

                    "metadata": {

                        "source":
                            source,

                        "page_number":
                            None,

                        "paragraph_index":
                            paragraph_index,

                        "section_heading":
                            None,

                        "chunk_index":
                            chunk_index,

                        "chunking_strategy":
                            "semantic",

                        "document_type":
                            "docx",

                        "word_count":
                            current_word_count
                    }
                }
            )

            chunk_index += 1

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
        "Semantic chunks saved to:"
    )

    print(
        OUTPUT_FILE
    )


# ============================================================
# Verify metadata
# ============================================================

def verify_chunks(chunks):

    print()
    print("=" * 70)
    print("DOCX SEMANTIC CHUNKING")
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

    missing_index = sum(
        1
        for chunk in chunks
        if chunk["metadata"].get(
            "chunk_index"
        ) is None
    )

    print(
        f"Missing source references: "
        f"{missing_source}"
    )

    print(
        f"Missing chunk indexes: "
        f"{missing_index}"
    )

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
    print("DAY 16 - DOCX SEMANTIC CHUNKING")
    print("=" * 70)

    print(
        f"\nInput:\n{INPUT_FILE}"
    )

    print(
        "\nEmbedding model: NONE"
    )

    print(
        "Semantic method: keyword/topic continuity"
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
    print("SEMANTIC CHUNKING COMPLETE")
    print("=" * 70)


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    main()