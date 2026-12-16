
from pathlib import Path
import csv
import math

# ============================================================
# BLENDBREAKER TRAINING LABEL VALIDATION
# Read-only: original dataset files are never modified.
# ============================================================

DATASET_ROOT = Path(
    r"C:\Users\LEOVO\Downloads\COD10K-v3\COD10K-v3\Train"
)

IMAGE_DIR = DATASET_ROOT / "Image"
DETECTION_DIR = DATASET_ROOT / "detection" / "labels" / "train"
SEGMENTATION_DIR = DATASET_ROOT / "segmentation" / "labels"

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "dataset_audit"

CSV_REPORT = OUTPUT_DIR / "training_label_validation.csv"
SUMMARY_REPORT = OUTPUT_DIR / "training_label_validation_summary.txt"

IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"
}


def get_images():
    if not IMAGE_DIR.is_dir():
        raise FileNotFoundError(f"Image folder not found: {IMAGE_DIR}")

    return {
        path.stem.lower(): path.name
        for path in IMAGE_DIR.iterdir()
        if path.is_file()
        and path.suffix.lower() in IMAGE_EXTENSIONS
    }


def validate_file(path, label_type):
    """
    Detection: class x_center y_center width height
    Segmentation: class x1 y1 x2 y2 x3 y3 ...
    """
    errors = []
    warnings = []
    line_count = 0

    if not path.is_file():
        return "MISSING", ["Label file missing"], warnings, line_count

    try:
        content = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return "UNREADABLE", [str(exc)], warnings, line_count

    if not content.strip():
        return "INVALID", ["Label file is empty"], warnings, line_count

    for line_number, line in enumerate(content.splitlines(), start=1):
        if not line.strip():
            continue

        line_count += 1
        parts = line.split()

        try:
            class_value = float(parts[0])
            if not math.isfinite(class_value) or class_value < 0:
                raise ValueError("Class ID must be a non-negative number")
            if not class_value.is_integer():
                raise ValueError("Class ID must be an integer")

            coordinates = [float(value) for value in parts[1:]]

            if not coordinates:
                raise ValueError("No coordinates found")

            if not all(math.isfinite(value) for value in coordinates):
                raise ValueError("Coordinates contain NaN or infinity")

            if any(value < 0 or value > 1 for value in coordinates):
                raise ValueError("Coordinate outside normalized range [0, 1]")

            if label_type == "detection":
                if len(parts) != 5:
                    raise ValueError(
                        f"Detection expects 5 values per line; got {len(parts)}"
                    )

                _, x_center, y_center, width, height = (
                    [class_value] + coordinates
                )

                if width <= 0 or height <= 0:
                    raise ValueError("Bounding-box width/height must be positive")

                if (
                    x_center - width / 2 < -1e-6
                    or x_center + width / 2 > 1 + 1e-6
                    or y_center - height / 2 < -1e-6
                    or y_center + height / 2 > 1 + 1e-6
                ):
                    warnings.append(
                        f"Line {line_number}: bounding box extends outside image"
                    )

            elif label_type == "segmentation":
                if len(coordinates) < 6:
                    raise ValueError(
                        "Polygon needs at least 3 coordinate pairs"
                    )

                if len(coordinates) % 2 != 0:
                    raise ValueError(
                        "Polygon must have an even number of coordinates"
                    )

        except (ValueError, IndexError) as exc:
            errors.append(f"Line {line_number}: {exc}")

    if line_count == 0:
        errors.append("No non-empty label lines found")

    status = "INVALID" if errors else ("WARNING" if warnings else "VALID")
    return status, errors, warnings, line_count


def main():
    print("=" * 65)
    print("BLENDBREAKER TRAINING LABEL VALIDATION")
    print("=" * 65)

    for folder in (DETECTION_DIR, SEGMENTATION_DIR):
        if not folder.is_dir():
            print(f"\nERROR: Required folder not found:\n{folder}")
            return

    try:
        original_images = get_images()
    except FileNotFoundError as exc:
        print(f"\nERROR: {exc}")
        return

    if not original_images:
        print("ERROR: No original images found.")
        return

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    tasks = [
        ("detection", DETECTION_DIR),
        ("segmentation", SEGMENTATION_DIR),
    ]

    rows = []
    summary = [
        "BLENDBREAKER TRAINING LABEL VALIDATION",
        "=" * 65,
        f"Original images: {len(original_images)}",
        "",
    ]

    for label_type, label_dir in tasks:
        print(f"\nChecking {label_type} labels...")

        label_files = sorted(label_dir.glob("*.txt"))
        indexed_labels = {p.stem.lower(): p for p in label_files}

        valid_count = 0
        invalid_count = 0
        warning_count = 0
        missing_count = 0
        extra_count = 0

        # Check every original image has a corresponding label.
        for index, (image_stem, image_name) in enumerate(
            sorted(original_images.items()), start=1
        ):
            label_path = indexed_labels.get(image_stem)

            if label_path is None:
                status = "MISSING"
                errors = ["No label file matching original image"]
                warnings = []
                line_count = 0
                missing_count += 1
                label_name = ""
            else:
                label_name = label_path.name
                status, errors, warnings, line_count = validate_file(
                    label_path, label_type
                )

                if status == "VALID":
                    valid_count += 1
                elif status == "WARNING":
                    warning_count += 1
                else:
                    invalid_count += 1

            rows.append({
                "label_type": label_type,
                "image_filename": image_name,
                "label_filename": label_name,
                "status": status,
                "nonempty_lines": line_count,
                "errors": " | ".join(errors),
                "warnings": " | ".join(warnings),
            })

            if index % 500 == 0 or index == len(original_images):
                print(
                    f"  Checked {index}/{len(original_images)} "
                    "original images..."
                )

        extra_stems = set(indexed_labels) - set(original_images)
        extra_count = len(extra_stems)

        # Also record TXT files that don't correspond to any original image.
        for stem in sorted(extra_stems):
            path = indexed_labels[stem]
            status, errors, warnings, line_count = validate_file(
                path, label_type
            )
            rows.append({
                "label_type": label_type,
                "image_filename": "",
                "label_filename": path.name,
                "status": "EXTRA_" + status,
                "nonempty_lines": line_count,
                "errors": " | ".join(errors),
                "warnings": " | ".join(warnings),
            })

        summary.extend([
            f"{label_type.upper()}",
            f"  Label TXT files: {len(label_files)}",
            f"  Valid files: {valid_count}",
            f"  Files with warnings: {warning_count}",
            f"  Invalid/unreadable files: {invalid_count}",
            f"  Missing labels: {missing_count}",
            f"  Extra label files: {extra_count}",
            "",
        ])

        print(f"  TXT files: {len(label_files)}")
        print(f"  Valid: {valid_count}")
        print(f"  Warnings: {warning_count}")
        print(f"  Invalid/unreadable: {invalid_count}")
        print(f"  Missing labels: {missing_count}")
        print(f"  Extra labels: {extra_count}")

    with CSV_REPORT.open(
        "w", newline="", encoding="utf-8-sig"
    ) as file:
        fieldnames = [
            "label_type",
            "image_filename",
            "label_filename",
            "status",
            "nonempty_lines",
            "errors",
            "warnings",
        ]
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    summary.extend([
        f"Detailed CSV report: {CSV_REPORT}",
        f"Summary report: {SUMMARY_REPORT}",
        "",
        "Read-only validation. No original files were modified.",
        "VALID means format/range checks passed, not that labels are",
        "visually accurate or scientifically correct.",
    ])

    SUMMARY_REPORT.write_text("\n".join(summary), encoding="utf-8")

    print("\n" + "=" * 65)
    print("VALIDATION COMPLETE")
    print(f"CSV report: {CSV_REPORT}")
    print(f"Summary: {SUMMARY_REPORT}")
    print("Original images and labels were not modified.")


if __name__ == "__main__":
    main()
