"""
Day 16 - PDF Ingestion

Pipeline:

Raw PDF
   ↓
PyPDF extraction
   ↓
PDFPlumber extraction
   ↓
Comparison
   ↓
Save processed JSON files
   ↓
canonical_pages.json
   ↓
Used later by chunking strategies
"""

from pathlib import Path
import json

from pypdf import PdfReader
import pdfplumber


# ============================================================
# Paths
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

PDF_FILE = (
    BASE_DIR
    / "data"
    / "raw"
    / "MACHINE LEARNING.pdf"
)

PROCESSED_DIR = (
    BASE_DIR
    / "data"
    / "processed"
    / "pdf"
)

PROCESSED_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# Utility
# ============================================================

def save_json(data, filename):
    """
    Save Python data as JSON inside data/processed/pdf/
    """

    output_file = PROCESSED_DIR / filename

    with open(
        output_file,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(
        f"Saved: {output_file}"
    )


# ============================================================
# PyPDF Extraction
# ============================================================

def extract_with_pypdf(pdf_path):
    """
    Extract text from every page using PyPDF.
    """

    reader = PdfReader(pdf_path)

    pages = []

    for page_number, page in enumerate(
        reader.pages,
        start=1
    ):

        text = page.extract_text() or ""

        pages.append(
            {
                "page": page_number,
                "text": text,
                "characters": len(text),
                "words": len(text.split())
            }
        )

    return pages


# ============================================================
# PDFPlumber Extraction
# ============================================================

def extract_with_pdfplumber(pdf_path):
    """
    Extract text, tables and image information
    using PDFPlumber.
    """

    pages = []

    with pdfplumber.open(pdf_path) as pdf:

        for page_number, page in enumerate(
            pdf.pages,
            start=1
        ):

            text = page.extract_text() or ""

            tables = page.extract_tables()

            images = page.images

            pages.append(
                {
                    "page": page_number,
                    "text": text,
                    "characters": len(text),
                    "words": len(text.split()),
                    "tables": tables,
                    "table_count": len(tables),
                    "image_count": len(images)
                }
            )

    return pages


# ============================================================
# Comparison Report
# ============================================================

def create_comparison_report(
    pypdf_pages,
    plumber_pages
):
    """
    Create page-level comparison data.
    """

    report = []

    for pypdf_page, plumber_page in zip(
        pypdf_pages,
        plumber_pages
    ):

        report.append(
            {
                "page": pypdf_page["page"],

                "pypdf": {
                    "characters":
                        pypdf_page["characters"],

                    "words":
                        pypdf_page["words"],

                    "empty":
                        not bool(
                            pypdf_page["text"].strip()
                        )
                },

                "pdfplumber": {
                    "characters":
                        plumber_page["characters"],

                    "words":
                        plumber_page["words"],

                    "empty":
                        not bool(
                            plumber_page["text"].strip()
                        ),

                    "table_count":
                        plumber_page["table_count"],

                    "image_count":
                        plumber_page["image_count"]
                }
            }
        )

    return report


# ============================================================
# Canonical Pages
# ============================================================

def create_canonical_pages(plumber_pages):
    """
    Create the page-level document that will be used
    by the chunking pipeline.

    PDFPlumber is selected here because it gives us:

    - page number
    - extracted text
    - tables
    - image count

    Chunking will operate on the extracted text while
    preserving page-level metadata.
    """

    canonical_pages = []

    for page in plumber_pages:

        canonical_pages.append(
            {
                "source": PDF_FILE.name,

                "page": page["page"],

                "text": page["text"],

                "characters": page["characters"],

                "words": page["words"],

                "table_count":
                    page["table_count"],

                "image_count":
                    page["image_count"]
            }
        )

    return canonical_pages


# ============================================================
# Summary
# ============================================================

def print_summary(
    pypdf_pages,
    plumber_pages
):

    print()
    print("=" * 70)
    print("PDF INGESTION SUMMARY")
    print("=" * 70)

    print(
        f"PDF: {PDF_FILE.name}"
    )

    print()
    print("-" * 70)
    print("PyPDF")
    print("-" * 70)

    pypdf_characters = sum(
        page["characters"]
        for page in pypdf_pages
    )

    pypdf_words = sum(
        page["words"]
        for page in pypdf_pages
    )

    pypdf_empty = sum(
        1
        for page in pypdf_pages
        if not page["text"].strip()
    )

    print(
        f"Pages extracted : {len(pypdf_pages)}"
    )

    print(
        f"Characters      : {pypdf_characters}"
    )

    print(
        f"Words           : {pypdf_words}"
    )

    print(
        f"Empty pages     : {pypdf_empty}"
    )

    print()
    print("-" * 70)
    print("PDFPlumber")
    print("-" * 70)

    plumber_characters = sum(
        page["characters"]
        for page in plumber_pages
    )

    plumber_words = sum(
        page["words"]
        for page in plumber_pages
    )

    plumber_empty = sum(
        1
        for page in plumber_pages
        if not page["text"].strip()
    )

    total_tables = sum(
        page["table_count"]
        for page in plumber_pages
    )

    total_images = sum(
        page["image_count"]
        for page in plumber_pages
    )

    print(
        f"Pages extracted : {len(plumber_pages)}"
    )

    print(
        f"Characters      : {plumber_characters}"
    )

    print(
        f"Words           : {plumber_words}"
    )

    print(
        f"Empty pages     : {plumber_empty}"
    )

    print(
        f"Tables detected : {total_tables}"
    )

    print(
        f"Images detected : {total_images}"
    )

    print()
    print(
        f"Processed files : {PROCESSED_DIR}"
    )


# ============================================================
# Main
# ============================================================

def main():

    if not PDF_FILE.exists():

        print(
            f"ERROR: PDF not found:\n{PDF_FILE}"
        )

        return

    print()
    print("=" * 70)
    print("DAY 16 - PDF INGESTION")
    print("=" * 70)

    # --------------------------------------------------------
    # PyPDF
    # --------------------------------------------------------

    print()
    print("Running PyPDF extraction...")

    pypdf_pages = extract_with_pypdf(
        PDF_FILE
    )

    print(
        f"PyPDF pages: {len(pypdf_pages)}"
    )

    # --------------------------------------------------------
    # Save PyPDF result
    # --------------------------------------------------------

    save_json(
        pypdf_pages,
        "pypdf_pages.json"
    )

    # --------------------------------------------------------
    # PDFPlumber
    # --------------------------------------------------------

    print()
    print("Running PDFPlumber extraction...")

    plumber_pages = extract_with_pdfplumber(
        PDF_FILE
    )

    print(
        f"PDFPlumber pages: {len(plumber_pages)}"
    )

    # --------------------------------------------------------
    # Save PDFPlumber result
    # --------------------------------------------------------

    save_json(
        plumber_pages,
        "pdfplumber_pages.json"
    )

    # --------------------------------------------------------
    # Comparison
    # --------------------------------------------------------

    comparison_report = create_comparison_report(
        pypdf_pages,
        plumber_pages
    )

    save_json(
        comparison_report,
        "comparison_report.json"
    )

    # --------------------------------------------------------
    # Canonical document
    # --------------------------------------------------------

    canonical_pages = create_canonical_pages(
        plumber_pages
    )

    save_json(
        canonical_pages,
        "canonical_pages.json"
    )

    # --------------------------------------------------------
    # Summary
    # --------------------------------------------------------

    print_summary(
        pypdf_pages,
        plumber_pages
    )

    print()
    print("=" * 70)
    print("PDF INGESTION COMPLETE")
    print("=" * 70)


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    main()