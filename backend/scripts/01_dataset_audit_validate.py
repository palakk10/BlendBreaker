
from pathlib import Path
import csv
from collections import Counter

from PIL import Image, UnidentifiedImageError


# ============================================================
# CONFIGURATION
# ============================================================

DATASET_ROOT = Path(
    r"C:\Users\LEOVO\Downloads\COD10K-v3\COD10K-v3\Train\Image"
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_DIR = PROJECT_ROOT / "outputs" / "dataset_audit"
SUMMARY_FILE = OUTPUT_DIR / "audit_summary.txt"
CSV_FILE = OUTPUT_DIR / "image_validation.csv"

SUPPORTED_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".bmp",
    ".tif",
    ".tiff",
    ".webp",
}


# ============================================================
# MAIN AUDIT
# ============================================================

def main():
    print("=" * 60)
    print("BLENDBREAKER DATASET AUDIT")
    print("=" * 60)

    # Check the exact Image folder before scanning.
    if not DATASET_ROOT.exists():
        print("\nERROR: Image folder was not found!")
        print(f"Expected path: {DATASET_ROOT}")
        print("Please check the dataset path.")
        return

    if not DATASET_ROOT.is_dir():
        print("\nERROR: The dataset path is not a folder.")
        print(f"Path: {DATASET_ROOT}")
        return

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # IMPORTANT: iterdir() scans this folder only.
    # It does not recursively scan other folders.
    image_files = sorted(
        file
        for file in DATASET_ROOT.iterdir()
        if file.is_file()
        and file.suffix.lower() in SUPPORTED_EXTENSIONS
    )

    file_types = Counter(
        file.suffix.lower() for file in DATASET_ROOT.iterdir()
        if file.is_file()
    )

    total_files = sum(1 for item in DATASET_ROOT.iterdir() if item.is_file())

    readable_count = 0
    zero_byte_count = 0
    corrupt_count = 0
    validation_rows = []

    print(f"Image folder: {DATASET_ROOT}")
    print(f"Total files in Image folder: {total_files}")
    print(f"Image files to validate: {len(image_files)}")
    print("\nFile types:")

    for extension, count in sorted(file_types.items()):
        print(f"  {extension}: {count}")

    print("\nStarting image validation...")

    for index, image_path in enumerate(image_files, start=1):
        status = "READABLE"
        width = ""
        height = ""
        image_format = ""
        file_size = image_path.stat().st_size

        if file_size == 0:
            status = "ZERO_BYTE"
            zero_byte_count += 1
        else:
            try:
                # Verify image integrity.
                with Image.open(image_path) as img:
                    img.verify()

                # Reopen after verify to retrieve image details.
                with Image.open(image_path) as img:
                    width, height = img.size
                    image_format = img.format or ""

                readable_count += 1

            except (
                UnidentifiedImageError,
                OSError,
                ValueError,
                SyntaxError,
            ):
                status = "CORRUPT_OR_UNREADABLE"
                corrupt_count += 1

        validation_rows.append({
            "filename": image_path.name,
            "extension": image_path.suffix.lower(),
            "file_size_bytes": file_size,
            "width": width,
            "height": height,
            "format": image_format,
            "status": status,
        })

        if index % 250 == 0 or index == len(image_files):
            print(f"Validated {index}/{len(image_files)} images...")

    # Save validation details to CSV.
    with CSV_FILE.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as csv_file:
        fieldnames = [
            "filename",
            "extension",
            "file_size_bytes",
            "width",
            "height",
            "format",
            "status",
        ]

        writer = csv.DictWriter(
            csv_file,
            fieldnames=fieldnames
        )
        writer.writeheader()
        writer.writerows(validation_rows)

    # Create summary report.
    summary_lines = [
        "=" * 60,
        "BLENDBREAKER DATASET AUDIT",
        "=" * 60,
        f"Dataset path: {DATASET_ROOT}",
        f"Total files in Image folder: {total_files}",
        f"Image files found: {len(image_files)}",
        "",
        "File types:",
    ]

    for extension, count in sorted(file_types.items()):
        summary_lines.append(f"  {extension}: {count}")

    summary_lines.extend([
        "",
        f"Readable images: {readable_count}",
        f"Zero-byte images: {zero_byte_count}",
        f"Corrupt/unreadable images: {corrupt_count}",
        "",
        f"Summary file: {SUMMARY_FILE}",
        f"Image details: {CSV_FILE}",
        "",
        "Only the Image folder was scanned.",
        "Original dataset files were not modified.",
    ])

    summary_text = "\n".join(summary_lines)

    SUMMARY_FILE.write_text(summary_text, encoding="utf-8")

    print("\n" + "=" * 60)
    print("AUDIT COMPLETE")
    print("=" * 60)
    print(f"Readable images: {readable_count}")
    print(f"Zero-byte images: {zero_byte_count}")
    print(f"Unreadable/corrupt images: {corrupt_count}")
    print(f"\nSummary: {SUMMARY_FILE}")
    print(f"Image details: {CSV_FILE}")
    print("\nOriginal dataset was not modified.")


if __name__ == "__main__":
    main()
