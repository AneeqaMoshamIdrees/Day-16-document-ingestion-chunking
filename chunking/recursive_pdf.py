"""
Day 16 - Recursive Chunking

Input:
    data/processed/pdf/canonical_pages.json

Output:
    data/processed/chunks/pdf/recursive/recursive_chunks.json

Recursive chunking attempts to preserve natural text boundaries
by recursively splitting using separators such as:

    paragraph -> line -> sentence-like boundary -> word -> character
"""

from pathlib import Path
import json

from langchain_text_splitters import RecursiveCharacterTextSplitter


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

OUTPUT_FILE = OUTPUT_DIR / "recursive_chunks.json"


# ============================================================
# Chunk configuration
# ============================================================

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200


# ============================================================
# Load processed document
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
# Recursive chunking
# ============================================================

def create_chunks(pages):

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

    global_chunk_index = 0

    for page in pages:

        text = page.get("text", "").strip()

        if not text:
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
        # Split the page text recursively
        # ----------------------------------------------------

        page_chunks = splitter.split_text(text)

        for chunk_text in page_chunks:

            chunk_text = chunk_text.strip()

            if not chunk_text:
                continue

            chunks.append(
                {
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
                            "recursive",

                        "chunk_size":
                            CHUNK_SIZE,

                        "chunk_overlap":
                            CHUNK_OVERLAP,

                        "character_count":
                            len(chunk_text),

                        "word_count":
                            len(chunk_text.split())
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
        f"Saved chunks to:\n{OUTPUT_FILE}"
    )


# ============================================================
# Verify metadata
# ============================================================

def verify_chunks(chunks):

    print()
    print("=" * 70)
    print("RECURSIVE CHUNK VERIFICATION")
    print("=" * 70)

    print(
        f"Total chunks: {len(chunks)}"
    )

    missing_source = 0
    missing_page = 0
    oversized_chunks = 0

    for chunk in chunks:

        metadata = chunk["metadata"]

        if not metadata.get("source"):
            missing_source += 1

        if metadata.get("page_number") is None:
            missing_page += 1

        if len(chunk["text"]) > CHUNK_SIZE:
            oversized_chunks += 1

    print(
        f"Missing source references: "
        f"{missing_source}"
    )

    print(
        f"Missing page numbers: "
        f"{missing_page}"
    )

    print(
        f"Chunks over configured size: "
        f"{oversized_chunks}"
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

    print()
    print("=" * 70)
    print("DAY 16 - RECURSIVE CHUNKING")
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

    pages = load_pages()

    print()
    print(
        f"Loaded {len(pages)} processed pages."
    )

    chunks = create_chunks(pages)

    save_chunks(chunks)

    verify_chunks(chunks)

    print()
    print("=" * 70)
    print("RECURSIVE CHUNKING COMPLETE")
    print("=" * 70)


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    main()