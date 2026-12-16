
from pathlib import Path
import csv

# ============================================================
# BLENDBREAKER: IMAGE-MASK MATCHING AUDIT
# ============================================================

DATASET_ROOT = Path(
    r"C:\Users\LEOVO\Downloads\COD10K-v3\COD10K-v3\Train"
)

IMAGE_FOLDER = DATASET_ROOT / "Image"

MASK_FOLDERS = {
    "GT_Object": DATASET_ROOT / "GT_Object",
    "GT_Instance": DATASET_ROOT / "GT_Instance",
    "GT_Edge": DATASET_ROOT / "GT_Edge",
}

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "dataset_audit"

REPORT_CSV = OUTPUT_DIR / "image_mask_matching.csv"
SUMMARY_TXT = OUTPUT_DIR / "mask_matching_summary.txt"

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"}
MASK_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"}

# Allow either a matching filename stem or a common mask suffix.
MASK_SUFFIXES = {
    "GT_Object": ("", "_object", "_mask", "_gt_object"),
    "GT_Instance": ("", "_instance", "_mask", "_gt_instance"),
    "GT_Edge": ("", "_edge", "_mask", "_gt_edge"),
}


def normalized_stem(stem):
    """Normalize a filename stem for case-insensitive matching."""
    return stem.strip().lower()


def build_mask_index(folder):
    """Index files directly inside a mask folder by filename stem."""
    index = {}

    for path in folder.iterdir():
        if path.is_file() and path.suffix.lower() in MASK_EXTENSIONS:
            key = normalized_stem(path.stem)
            index.setdefault(key, []).append(path.name)

    return index


def find_matching_mask(image_stem, mask_index, suffixes):
    """Find a mask with the same stem or a recognized suffix."""
    base = normalized_stem(image_stem)

    for suffix in suffixes:
        candidate = base + suffix
        if candidate in mask_index:
            return mask_index[candidate][0]

    return ""


def main():
    print("=" * 65)
    print("BLENDBREAKER IMAGE-MASK MATCHING AUDIT")
    print("=" * 65)

    if not IMAGE_FOLDER.is_dir():
        print(f"ERROR: Image folder not found:\n{IMAGE_FOLDER}")
        return

    missing_folders = [
        str(path) for path in MASK_FOLDERS.values()
        if not path.is_dir()
    ]

    if missing_folders:
        print("ERROR: These expected mask folders were not found:")
        for folder in missing_folders:
            print(f"  {folder}")
        print("\nPlease verify the folder names before running again.")
        return

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Scan only files directly inside Image; no recursive scanning.
    images = sorted(
        path for path in IMAGE_FOLDER.iterdir()
        if path.is_file()
        and path.suffix.lower() in IMAGE_EXTENSIONS
    )

    mask_indexes = {
        name: build_mask_index(folder)
        for name, folder in MASK_FOLDERS.items()
    }

    mask_counts = {
        name: sum(len(files) for files in index.values())
        for name, index in mask_indexes.items()
    }

    rows = []
    matched_counts = {name: 0 for name in MASK_FOLDERS}
    missing_counts = {name: 0 for name in MASK_FOLDERS}

    for number, image in enumerate(images, start=1):
        row = {
            "image_filename": image.name,
            "GT_Object_match": "",
            "GT_Object_mask_filename": "",
            "GT_Instance_match": "",
            "GT_Instance_mask_filename": "",
            "GT_Edge_match": "",
            "GT_Edge_mask_filename": "",
        }

        for folder_name, mask_index in mask_indexes.items():
            matched_file = find_matching_mask(
                image.stem,
                mask_index,
                MASK_SUFFIXES[folder_name],
            )

            row[f"{folder_name}_match"] = (
                "YES" if matched_file else "NO"
            )
            row[f"{folder_name}_mask_filename"] = matched_file

            if matched_file:
                matched_counts[folder_name] += 1
            else:
                missing_counts[folder_name] += 1

        rows.append(row)

        if number % 250 == 0 or number == len(images):
            print(f"Checked {number}/{len(images)} original images...")

    fieldnames = [
        "image_filename",
        "GT_Object_match",
        "GT_Object_mask_filename",
        "GT_Instance_match",
        "GT_Instance_mask_filename",
        "GT_Edge_match",
        "GT_Edge_mask_filename",
    ]

    with REPORT_CSV.open(
        "w", newline="", encoding="utf-8-sig"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    summary = [
        "=" * 65,
        "BLENDBREAKER IMAGE-MASK MATCHING AUDIT",
        "=" * 65,
        f"Original images folder: {IMAGE_FOLDER}",
        f"Original images checked: {len(images)}",
        "",
        "Mask file counts:",
    ]

    for name in MASK_FOLDERS:
        summary.append(f"  {name}: {mask_counts[name]}")

    summary.extend(["", "Matching results:"])

    for name in MASK_FOLDERS:
        summary.append(
            f"  {name} matched: {matched_counts[name]}/{len(images)}"
        )
        summary.append(
            f"  {name} missing: {missing_counts[name]}"
        )

    all_matched = sum(
        1 for row in rows
        if all(row[f"{name}_match"] == "YES" for name in MASK_FOLDERS)
    )

    summary.extend([
        "",
        f"Images with all three masks matched: {all_matched}/{len(images)}",
        f"Images missing one or more masks: {len(images) - all_matched}",
        "",
        f"Detailed CSV report: {REPORT_CSV}",
        f"Summary report: {SUMMARY_TXT}",
        "",
        "Audit only: original dataset files were not modified.",
    ])

    SUMMARY_TXT.write_text("\n".join(summary), encoding="utf-8")

    print("\n" + "=" * 65)
    print("AUDIT COMPLETE")
    print("=" * 65)

    for name in MASK_FOLDERS:
        print(
            f"{name}: {matched_counts[name]} matched, "
            f"{missing_counts[name]} missing"
        )

    print(f"\nAll three masks matched: {all_matched}/{len(images)}")
    print(f"CSV report: {REPORT_CSV}")
    print(f"Summary: {SUMMARY_TXT}")
    print("\nOriginal dataset was not modified.")


if __name__ == "__main__":
    main()
