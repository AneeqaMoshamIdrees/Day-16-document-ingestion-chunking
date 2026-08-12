"""
Day 16 - OCR Ingestion for Image-Based DOCX

Pipeline:

DOCX
  ↓
Extract embedded images
  ↓
Pillow image processing
  ↓
Tesseract OCR
  ↓
OCR text
  ↓
JSON + TXT output
"""

from pathlib import Path
import json
import io

from docx import Document
from PIL import Image, ImageOps
import pytesseract


# ============================================================
# Paths
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "raw"
    / "image.docx"
)

OUTPUT_DIR = (
    BASE_DIR
    / "data"
    / "processed"
    / "ocr"
)

IMAGE_DIR = (
    OUTPUT_DIR
    / "images"
)

TEXT_DIR = (
    OUTPUT_DIR
    / "text"
)

JSON_FILE = (
    OUTPUT_DIR
    / "ocr_results.json"
)

TEXT_FILE = (
    OUTPUT_DIR
    / "ocr_full_text.txt"
)


# ============================================================
# Verify input
# ============================================================

def check_input():

    if not INPUT_FILE.exists():

        raise FileNotFoundError(
            f"DOCX not found:\n{INPUT_FILE}"
        )


# ============================================================
# Image preprocessing
# ============================================================

def preprocess_image(image):

    # Convert to grayscale
    image = ImageOps.grayscale(
        image
    )

    # Improve contrast
    image = ImageOps.autocontrast(
        image
    )

    return image


# ============================================================
# Extract images and OCR
# ============================================================

def extract_images_and_ocr():

    document = Document(
        INPUT_FILE
    )

    results = []

    image_index = 0

    # --------------------------------------------------------
    # DOCX relationships
    # --------------------------------------------------------

    for relationship in document.part.rels.values():

        if "image" not in relationship.reltype:
            continue

        image_index += 1

        image_data = relationship.target_part.blob

        # ----------------------------------------------------
        # Open image
        # ----------------------------------------------------

        image = Image.open(
            io.BytesIO(image_data)
        )

        # ----------------------------------------------------
        # Save original image
        # ----------------------------------------------------

        image_filename = (
            f"image_{image_index}.png"
        )

        image_path = (
            IMAGE_DIR
            / image_filename
        )

        image.convert(
            "RGB"
        ).save(
            image_path
        )

        # ----------------------------------------------------
        # Preprocess
        # ----------------------------------------------------

        processed_image = (
            preprocess_image(
                image
            )
        )

        # ----------------------------------------------------
        # OCR
        # ----------------------------------------------------

        text = pytesseract.image_to_string(
            processed_image,
            config="--psm 6"
        )

        text = text.strip()

        # ----------------------------------------------------
        # Save individual OCR text
        # ----------------------------------------------------

        text_filename = (
            f"image_{image_index}.txt"
        )

        text_path = (
            TEXT_DIR
            / text_filename
        )

        with open(
            text_path,
            "w",
            encoding="utf-8"
        ) as file:

            file.write(text)

        # ----------------------------------------------------
        # Store metadata
        # ----------------------------------------------------

        results.append(
            {
                "image_index":
                    image_index,

                "source":
                    INPUT_FILE.name,

                "image_file":
                    str(image_path),

                "ocr_text_file":
                    str(text_path),

                "width":
                    image.width,

                "height":
                    image.height,

                "characters":
                    len(text),

                "words":
                    len(text.split()),

                "text":
                    text
            }
        )

    return results


# ============================================================
# Save JSON
# ============================================================

def save_json(results):

    with open(
        JSON_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )


# ============================================================
# Save complete text
# ============================================================

def save_full_text(results):

    with open(
        TEXT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        for result in results:

            file.write(
                "\n"
                + "=" * 70
                + "\n"
            )

            file.write(
                f"IMAGE {result['image_index']}\n"
            )

            file.write(
                "=" * 70
                + "\n\n"
            )

            file.write(
                result["text"]
            )

            file.write("\n\n")


# ============================================================
# Print summary
# ============================================================

def print_summary(results):

    print()
    print("=" * 70)
    print("DAY 16 - DOCX OCR INGESTION")
    print("=" * 70)

    print(
        f"Source: {INPUT_FILE}"
    )

    print(
        f"Images detected: {len(results)}"
    )

    total_characters = sum(
        result["characters"]
        for result in results
    )

    total_words = sum(
        result["words"]
        for result in results
    )

    print(
        f"Total OCR characters: "
        f"{total_characters}"
    )

    print(
        f"Total OCR words: "
        f"{total_words}"
    )

    print()
    print(
        f"Images saved to:\n{IMAGE_DIR}"
    )

    print()
    print(
        f"OCR text saved to:\n{TEXT_DIR}"
    )

    print()
    print(
        f"JSON report:\n{JSON_FILE}"
    )

    print()
    print(
        f"Full OCR text:\n{TEXT_FILE}"
    )


# ============================================================
# Main
# ============================================================

def main():

    check_input()

    # Create directories
    IMAGE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    TEXT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    print()
    print(
        "Extracting images from DOCX..."
    )

    results = extract_images_and_ocr()

    save_json(
        results
    )

    save_full_text(
        results
    )

    print_summary(
        results
    )


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    main()