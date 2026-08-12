"""
Day 16 - DOCX Ingestion

Extracts:

1. Paragraphs
2. Headings
3. Tables
4. Basic document structure

Input:
    data/raw/*.docx

Output:
    data/processed/docx/

The extracted content is saved instead of only
printing it to the terminal.
"""

from pathlib import Path
import json

from docx import Document


# ============================================================
# Paths
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = (
    BASE_DIR
    / "data"
    / "raw"
)

OUTPUT_DIR = (
    BASE_DIR
    / "data"
    / "processed"
    / "docx"
)

OUTPUT_FILE = (
    OUTPUT_DIR
    / "canonical_document.json"
)


# ============================================================
# Find DOCX
# ============================================================

def find_docx():

    files = list(
        RAW_DIR.glob("*.docx")
    )

    if not files:

        raise FileNotFoundError(
            f"No DOCX file found in:\n{RAW_DIR}"
        )

    print(
        f"DOCX found: {files[0]}"
    )

    return files[0]


# ============================================================
# Extract DOCX
# ============================================================

def extract_docx(docx_path):

    document = Document(
        docx_path
    )

    paragraphs = []
    tables = []

    # ========================================================
    # Paragraph extraction
    # ========================================================

    for index, paragraph in enumerate(
        document.paragraphs
    ):

        text = paragraph.text.strip()

        if not text:
            continue

        style_name = (
            paragraph.style.name
            if paragraph.style
            else None
        )

        is_heading = (
            style_name
            and style_name.startswith("Heading")
        )

        paragraphs.append(
            {
                "paragraph_index": index,
                "text": text,
                "style": style_name,
                "is_heading": bool(
                    is_heading
                )
            }
        )

    # ========================================================
    # Table extraction
    # ========================================================

    for table_index, table in enumerate(
        document.tables
    ):

        rows = []

        for row in table.rows:

            cells = []

            for cell in row.cells:

                cells.append(
                    cell.text.strip()
                )

            rows.append(
                cells
            )

        tables.append(
            {
                "table_index": table_index,
                "rows": rows,
                "row_count": len(rows),
                "column_count": (
                    max(
                        (
                            len(row)
                            for row in rows
                        ),
                        default=0
                    )
                )
            }
        )

    # ========================================================
    # Document result
    # ========================================================

    result = {

        "source": docx_path.name,

        "document_type": "docx",

        "paragraph_count": len(
            paragraphs
        ),

        "table_count": len(
            tables
        ),

        "paragraphs": paragraphs,

        "tables": tables
    }

    return result


# ============================================================
# Save result
# ============================================================

def save_result(result):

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
            result,
            file,
            indent=4,
            ensure_ascii=False
        )

    print()
    print(
        "DOCX extraction saved to:"
    )

    print(
        OUTPUT_FILE
    )


# ============================================================
# Summary
# ============================================================

def print_summary(result):

    print()
    print("=" * 70)
    print("DOCX INGESTION SUMMARY")
    print("=" * 70)

    print(
        f"Source: {result['source']}"
    )

    print(
        f"Paragraphs: "
        f"{result['paragraph_count']}"
    )

    print(
        f"Tables: "
        f"{result['table_count']}"
    )

    # --------------------------------------------------------
    # Headings
    # --------------------------------------------------------

    headings = [
        paragraph
        for paragraph in result["paragraphs"]
        if paragraph["is_heading"]
    ]

    print(
        f"Headings: {len(headings)}"
    )

    if headings:

        print()
        print("First headings:")

        for heading in headings[:10]:

            print(
                f"- {heading['text']}"
            )

    # --------------------------------------------------------
    # Tables
    # --------------------------------------------------------

    if result["tables"]:

        print()
        print("Table information:")

        for table in result["tables"]:

            print(
                f"Table "
                f"{table['table_index']}: "
                f"{table['row_count']} rows × "
                f"{table['column_count']} columns"
            )


# ============================================================
# Main
# ============================================================

def main():

    print()
    print("=" * 70)
    print("DAY 16 - DOCX INGESTION")
    print("=" * 70)

    docx_path = find_docx()

    print()
    print(
        f"Input:\n{docx_path}"
    )

    result = extract_docx(
        docx_path
    )

    save_result(
        result
    )

    print_summary(
        result
    )

    print()
    print("=" * 70)
    print("DOCX INGESTION COMPLETE")
    print("=" * 70)


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    main()