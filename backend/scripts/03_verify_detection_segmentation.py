
from pathlib import Path
import json
import csv

# ============================================================
# CONFIGURATION
# ============================================================

DATASET_ROOT = Path(
    r"C:\Users\LEOVO\Downloads\COD10K-v3\COD10K-v3\Train"
)

FOLDER_NAMES = ["detection", "segmentation"]

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "dataset_audit"

REPORT_CSV = OUTPUT_DIR / "detection_segmentation_file_audit.csv"
SUMMARY_TXT = OUTPUT_DIR / "detection_segmentation_audit_summary.txt"

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"}


def main():
    print("=" * 65)
    print("DETECTION AND SEGMENTATION FOLDER VERIFICATION")
    print("=" * 65)

    image_folder = DATASET_ROOT / "Image"

    if not image_folder.is_dir():
        print(f"ERROR: Original image folder not found: {image_folder}")
        return

    original_images = {
        p.stem.lower(): p.name
        for p in image_folder.iterdir()
        if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS
    }

    if not original_images:
        print("ERROR: No original images found.")
        return

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    report_rows = []
    summary_lines = [
        "BLENDBREAKER DETECTION/SEGMENTATION VERIFICATION",
        "=" * 65,
        f"Original images found: {len(original_images)}",
        "",
    ]

    for folder_name in FOLDER_NAMES:
        folder = DATASET_ROOT / folder_name

        print(f"\nChecking: {folder_name}")

        if not folder.is_dir():
            print("  ERROR: Folder not found.")
            summary_lines.append(f"{folder_name}: FOLDER MISSING")
            continue

        files = sorted(p for p in folder.iterdir() if p.is_file())
        print(f"  Files found: {len(files)}")

        matched_originals = set()
        invalid_json = 0
        empty_files = 0
        json_files = 0
        image_files = 0

        for file_path in files:
            suffix = file_path.suffix.lower()
            status = "FILE_PRESENT"
            details = ""

            if file_path.stat().st_size == 0:
                empty_files += 1
                status = "EMPTY_FILE"

            if suffix == ".json":
                json_files += 1
                try:
                    with file_path.open("r", encoding="utf-8-sig") as f:
                        json.load(f)
                    details = "Valid JSON syntax"
                except (json.JSONDecodeError, UnicodeDecodeError, OSError) as exc:
                    invalid_json += 1
                    status = "INVALID_JSON"
                    details = str(exc)

            elif suffix in IMAGE_EXTENSIONS:
                image_files += 1

            # Check whether filename matches an original image stem.
            stem = file_path.stem.lower()
            matched_stem = None

            if stem in original_images:
                matched_stem = stem
            else:
                # Handle common generated filename suffixes.
                for suffix_text in (
                    "_detection",
                    "_segmentation",
                    "_mask",
                    "_object",
                    "_instance",
                    "_edge",
                ):
                    if stem.endswith(suffix_text):
                        candidate = stem[:-len(suffix_text)]
                        if candidate in original_images:
                            matched_stem = candidate
                            break

            if matched_stem:
                matched_originals.add(matched_stem)
                original_name = original_images[matched_stem]
            else:
                original_name = ""

            report_rows.append({
                "folder": folder_name,
                "filename": file_path.name,
                "extension": suffix,
                "size_bytes": file_path.stat().st_size,
                "status": status,
                "matching_original_image": original_name,
                "details": details,
            })

        unmatched_count = len(original_images) - len(matched_originals)

        summary_lines.extend([
            f"{folder_name}:",
            f"  Total files: {len(files)}",
            f"  Image files: {image_files}",
            f"  JSON files: {json_files}",
            f"  Invalid JSON files: {invalid_json}",
            f"  Empty files: {empty_files}",
            f"  Original image stems matched: {len(matched_originals)}/{len(original_images)}",
            f"  Original image stems without a matching filename: {unmatched_count}",
            "",
        ])

        print(f"  Image files: {image_files}")
        print(f"  JSON files: {json_files}")
        print(f"  Invalid JSON files: {invalid_json}")
        print(f"  Empty files: {empty_files}")
        print(
            f"  Original image stems matched: "
            f"{len(matched_originals)}/{len(original_images)}"
        )

    with REPORT_CSV.open(
        "w", newline="", encoding="utf-8-sig"
    ) as f:
        fieldnames = [
            "folder",
            "filename",
            "extension",
            "size_bytes",
            "status",
            "matching_original_image",
            "details",
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(report_rows)

    summary_lines.extend([
        f"Detailed report: {REPORT_CSV}",
        f"Summary report: {SUMMARY_TXT}",
        "",
        "Read-only verification: no dataset files were modified.",
        "",
        "NOTE: Filename matching alone does not prove that detection "
        "labels or segmentation masks have the correct content or format.",
    ])

    SUMMARY_TXT.write_text("\n".join(summary_lines), encoding="utf-8")

    print("\n" + "=" * 65)
    print("VERIFICATION COMPLETE")
    print(f"CSV report: {REPORT_CSV}")
    print(f"Summary: {SUMMARY_TXT}")
    print("No dataset files were modified.")


if __name__ == "__main__":
    main()
