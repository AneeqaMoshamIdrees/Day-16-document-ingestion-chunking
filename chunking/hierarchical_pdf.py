"""
Day 16 - Hierarchical Chunking

Creates parent and child chunks while preserving
the document hierarchy.

Input:
    data/processed/pdf/canonical_pages.json

Output:
    data/processed/chunks/pdf/hierarchical/
        hierarchical_chunks.json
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

OUTPUT_FILE = (
    OUTPUT_DIR
    / "hierarchical_chunks.json"
)


# ============================================================
# Configuration
# ============================================================

# Parent chunk size
PARENT_MAX_WORDS = 500

# Child chunk size
CHILD_MAX_WORDS = 150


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

    text = re.sub(
        r"[ \t]+",
        " ",
        text
    )

    text = re.sub(
        r"\n{3,}",
        "\n\n",
        text
    )

    return text.strip()


# ============================================================
# Detect headings
# ============================================================

def is_heading(line):

    line = line.strip()

    if not line:
        return False

    words = line.split()

    if len(words) > 12:
        return False

    # Numbered headings
    if re.match(
        r"^\d+(\.\d+)*[\.)]?\s+",
        line
    ):
        return True

    # Uppercase headings
    if (
        len(line) > 2
        and line.upper() == line
        and any(
            char.isalpha()
            for char in line
        )
    ):
        return True

    return False


# ============================================================
# Split into logical blocks
# ============================================================

def split_into_blocks(text):

    text = clean_text(text)

    if not text:
        return []

    blocks = re.split(
        r"\n\s*\n",
        text
    )

    return [
        block.strip()
        for block in blocks
        if block.strip()
    ]


# ============================================================
# Split text into word groups
# ============================================================

def split_words(text, max_words):

    words = text.split()

    chunks = []

    for start in range(
        0,
        len(words),
        max_words
    ):

        chunk = " ".join(
            words[
                start:start + max_words
            ]
        )

        if chunk:
            chunks.append(chunk)

    return chunks


# ============================================================
# Create hierarchical chunks
# ============================================================

def create_chunks(pages):

    chunks = []

    global_chunk_index = 0
    parent_index = 0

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

        blocks = split_into_blocks(
            text
        )

        current_parent_blocks = []
        current_parent_words = 0
        current_heading = None

        # ====================================================
        # Build parent chunks
        # ====================================================

        for block in blocks:

            lines = block.splitlines()

            first_line = lines[0].strip()

            # ------------------------------------------------
            # New section
            # ------------------------------------------------

            if is_heading(first_line):

                if current_parent_blocks:

                    parent_text = "\n\n".join(
                        current_parent_blocks
                    )

                    create_parent_and_children(
                        chunks=chunks,
                        parent_text=parent_text,
                        source=source,
                        page_number=page_number,
                        section_heading=current_heading,
                        parent_index=parent_index,
                        global_chunk_index_ref=[
                            global_chunk_index
                        ],
                        child_max_words=CHILD_MAX_WORDS
                    )

                    global_chunk_index = (
                        chunks[-1]["metadata"]
                        ["chunk_index"]
                        + 1
                    )

                    parent_index += 1

                current_parent_blocks = [
                    block
                ]

                current_parent_words = len(
                    block.split()
                )

                current_heading = first_line

                continue

            block_words = len(
                block.split()
            )

            # ------------------------------------------------
            # Parent size boundary
            # ------------------------------------------------

            if (
                current_parent_blocks
                and current_parent_words
                + block_words
                > PARENT_MAX_WORDS
            ):

                parent_text = "\n\n".join(
                    current_parent_blocks
                )

                create_parent_and_children(
                    chunks=chunks,
                    parent_text=parent_text,
                    source=source,
                    page_number=page_number,
                    section_heading=current_heading,
                    parent_index=parent_index,
                    global_chunk_index_ref=[
                        global_chunk_index
                    ],
                    child_max_words=CHILD_MAX_WORDS
                )

                global_chunk_index = (
                    chunks[-1]["metadata"]
                    ["chunk_index"]
                    + 1
                )

                parent_index += 1

                current_parent_blocks = [
                    block
                ]

                current_parent_words = (
                    block_words
                )

            else:

                current_parent_blocks.append(
                    block
                )

                current_parent_words += (
                    block_words
                )

        # ====================================================
        # Save final parent chunk
        # ====================================================

        if current_parent_blocks:

            parent_text = "\n\n".join(
                current_parent_blocks
            )

            create_parent_and_children(
                chunks=chunks,
                parent_text=parent_text,
                source=source,
                page_number=page_number,
                section_heading=current_heading,
                parent_index=parent_index,
                global_chunk_index_ref=[
                    global_chunk_index
                ],
                child_max_words=CHILD_MAX_WORDS
            )

            parent_index += 1

            global_chunk_index = (
                chunks[-1]["metadata"]
                ["chunk_index"]
                + 1
            )

    return chunks


# ============================================================
# Parent + child creation
# ============================================================

def create_parent_and_children(
    chunks,
    parent_text,
    source,
    page_number,
    section_heading,
    parent_index,
    global_chunk_index_ref,
    child_max_words
):

    parent_chunk_index = (
        global_chunk_index_ref[0]
    )

    # --------------------------------------------------------
    # Create parent
    # --------------------------------------------------------

    chunks.append(
        {
            "text": parent_text,

            "metadata": {

                "source": source,

                "page_number":
                    page_number,

                "chunk_index":
                    parent_chunk_index,

                "parent_chunk_index":
                    None,

                "parent_id":
                    None,

                "chunk_level":
                    "parent",

                "child_index":
                    None,

                "section_heading":
                    section_heading,

                "chunking_strategy":
                    "hierarchical",

                "word_count":
                    len(
                        parent_text.split()
                    ),

                "character_count":
                    len(parent_text)
            }
        }
    )

    # --------------------------------------------------------
    # Parent identifier
    # --------------------------------------------------------

    parent_id = (
        f"parent_{parent_index}"
    )

    chunks[-1]["metadata"][
        "parent_id"
    ] = parent_id

    # --------------------------------------------------------
    # Create child chunks
    # --------------------------------------------------------

    child_chunks = split_words(
        parent_text,
        child_max_words
    )

    for child_index, child_text in enumerate(
        child_chunks
    ):

        global_chunk_index_ref[0] += 1

        chunks.append(
            {
                "text": child_text,

                "metadata": {

                    "source": source,

                    "page_number":
                        page_number,

                    "chunk_index":
                        global_chunk_index_ref[0],

                    "parent_chunk_index":
                        parent_chunk_index,

                    "parent_id":
                        parent_id,

                    "chunk_level":
                        "child",

                    "child_index":
                        child_index,

                    "section_heading":
                        section_heading,

                    "chunking_strategy":
                        "hierarchical",

                    "word_count":
                        len(
                            child_text.split()
                        ),

                    "character_count":
                        len(child_text)
                }
            }
        )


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
        f"Hierarchical chunks saved to:"
    )

    print(
        OUTPUT_FILE
    )


# ============================================================
# Verify hierarchy
# ============================================================

def verify_chunks(chunks):

    print()
    print("=" * 70)
    print("HIERARCHICAL CHUNK VERIFICATION")
    print("=" * 70)

    parent_count = 0
    child_count = 0

    missing_source = 0
    missing_page = 0
    missing_parent = 0

    for chunk in chunks:

        metadata = chunk["metadata"]

        if metadata.get("chunk_level") == "parent":

            parent_count += 1

        elif metadata.get("chunk_level") == "child":

            child_count += 1

            if not metadata.get(
                "parent_id"
            ):
                missing_parent += 1

        if not metadata.get("source"):

            missing_source += 1

        if metadata.get(
            "page_number"
        ) is None:

            missing_page += 1

    print(
        f"Total chunks : {len(chunks)}"
    )

    print(
        f"Parent chunks: {parent_count}"
    )

    print(
        f"Child chunks : {child_count}"
    )

    print(
        f"Missing source references: "
        f"{missing_source}"
    )

    print(
        f"Missing page numbers: "
        f"{missing_page}"
    )

    print(
        f"Children missing parent: "
        f"{missing_parent}"
    )

    # --------------------------------------------------------
    # Show examples
    # --------------------------------------------------------

    print()
    print("-" * 70)
    print("EXAMPLE HIERARCHY")
    print("-" * 70)

    shown_parent = False

    for chunk in chunks:

        metadata = chunk["metadata"]

        if (
            metadata.get("chunk_level")
            == "parent"
            and not shown_parent
        ):

            print()
            print("PARENT:")

            print(
                chunk["text"][:500]
            )

            print()
            print("Parent metadata:")

            print(
                json.dumps(
                    metadata,
                    indent=4,
                    ensure_ascii=False
                )
            )

            parent_id = metadata.get(
                "parent_id"
            )

            print()
            print(
                f"Children belonging to "
                f"{parent_id}:"
            )

            child_counter = 0

            for child in chunks:

                child_metadata = (
                    child["metadata"]
                )

                if (
                    child_metadata.get(
                        "parent_id"
                    )
                    == parent_id
                ):

                    print(
                        f"\nChild "
                        f"{child_counter}:"
                    )

                    print(
                        child["text"][:250]
                    )

                    child_counter += 1

            shown_parent = True

            break


# ============================================================
# Main
# ============================================================

def main():

    print()
    print("=" * 70)
    print("DAY 16 - HIERARCHICAL CHUNKING")
    print("=" * 70)

    print()
    print(
        f"Input:\n{INPUT_FILE}"
    )

    print()
    print(
        f"Parent maximum words: "
        f"{PARENT_MAX_WORDS}"
    )

    print(
        f"Child maximum words: "
        f"{CHILD_MAX_WORDS}"
    )

    pages = load_pages()

    print()
    print(
        f"Loaded {len(pages)} processed pages."
    )

    chunks = create_chunks(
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
    print("HIERARCHICAL CHUNKING COMPLETE")
    print("=" * 70)


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    main()