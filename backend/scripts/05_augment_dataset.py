
from pathlib import Path
from PIL import Image, ImageEnhance, ImageOps, UnidentifiedImageError
import shutil
import csv
import random
import sys
import math

# ============================================================
# BLENDBREAKER DATASET TOOL
# DEFAULT MODE: VERIFY ONLY
# Augmentation runs ONLY if --augment is explicitly supplied.
# ============================================================

DATASET_ROOT = Path(
    r"C:\Users\LEOVO\Downloads\COD10K-v3\COD10K-v3\Train"
)

IMAGE_DIR = DATASET_ROOT / "Image"
GT_FOLDERS = ["GT_Object", "GT_Instance", "GT_Edge"]
DETECTION_LABEL_DIR = DATASET_ROOT / "detection" / "labels" / "train"
SEGMENTATION_LABEL_DIR = DATASET_ROOT / "segmentation" / "labels"
OUTPUT_ROOT = DATASET_ROOT / "augmented"

IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"
}
MASK_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"}

BRIGHTNESS_RANGE = (0.85, 1.15)
CONTRAST_RANGE = (0.85, 1.15)
RANDOM_SEED = 42
random.seed(RANDOM_SEED)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = PROJECT_ROOT / "outputs" / "dataset_audit"


# ============================================================
# SHARED HELPERS
# ============================================================

def list_files(folder, extensions=None, recursive=False):
    if not folder.is_dir():
        return []

    iterator = folder.rglob("*") if recursive else folder.iterdir()

    return sorted(
        p for p in iterator
        if p.is_file()
        and (extensions is None or p.suffix.lower() in extensions)
    )


def find_files_by_stem(folder, extensions):
    result = {}

    for path in folder.rglob("*"):
        if path.is_file() and path.suffix.lower() in extensions:
            result.setdefault(path.stem.lower(), []).append(path)

    return result


def find_mask(stem, mask_index):
    stem = stem.lower()

    if stem in mask_index:
        matches = mask_index[stem]
        if len(matches) == 1:
            return matches[0]
        raise RuntimeError(f"Multiple masks found for '{stem}': {matches}")

    for suffix in (
        "_object", "_instance", "_edge", "_mask",
        "_gt_object", "_gt_instance", "_gt_edge",
    ):
        candidate = stem + suffix

        if candidate in mask_index:
            matches = mask_index[candidate]
            if len(matches) == 1:
                return matches[0]
            raise RuntimeError(
                f"Multiple masks found for '{candidate}': {matches}"
            )

    return None


def transform_yolo_label(source_path, destination_path, flip_x, label_type):
    """Transform normalized YOLO detection or segmentation labels."""
    output_lines = []
    content = source_path.read_text(encoding="utf-8-sig")

    for line_number, line in enumerate(content.splitlines(), start=1):
        if not line.strip():
            continue

        parts = line.split()

        if len(parts) < 2:
            raise ValueError(
                f"Invalid label: {source_path}, line {line_number}"
            )

        class_id = parts[0]
        coords = [float(value) for value in parts[1:]]

        if not all(math.isfinite(v) for v in coords):
            raise ValueError(
                f"Non-finite coordinate: {source_path}, line {line_number}"
            )

        if flip_x:
            if label_type == "detection":
                if len(coords) != 4:
                    raise ValueError(
                        f"Detection expects 4 coordinates: "
                        f"{source_path}, line {line_number}"
                    )
                coords[0] = 1.0 - coords[0]
            else:
                if len(coords) < 6 or len(coords) % 2:
                    raise ValueError(
                        f"Invalid segmentation polygon: "
                        f"{source_path}, line {line_number}"
                    )
                for i in range(0, len(coords), 2):
                    coords[i] = 1.0 - coords[i]

        formatted = [class_id] + [
            f"{value:.8f}".rstrip("0").rstrip(".")
            if value != 0 else "0"
            for value in coords
        ]

        output_lines.append(" ".join(formatted))

    destination_path.parent.mkdir(parents=True, exist_ok=True)
    destination_path.write_text(
        "\n".join(output_lines) + ("\n" if output_lines else ""),
        encoding="utf-8",
    )


def save_mask(source_path, destination_path, flip_x):
    destination_path.parent.mkdir(parents=True, exist_ok=True)

    if not flip_x:
        shutil.copy2(source_path, destination_path)
        return

    with Image.open(source_path) as source:
        ImageOps.mirror(source).save(destination_path)


def save_augmented_image(source_path, destination_path, flip_x, adjust_photo):
    destination_path.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(source_path) as source:
        image = source.convert("RGB")

    if flip_x:
        image = ImageOps.mirror(image)

    if adjust_photo:
        image = ImageEnhance.Brightness(image).enhance(
            random.uniform(*BRIGHTNESS_RANGE)
        )
        image = ImageEnhance.Contrast(image).enhance(
            random.uniform(*CONTRAST_RANGE)
        )

    ext = destination_path.suffix.lower()

    if ext in {".jpg", ".jpeg", ".webp"}:
        image.save(destination_path, quality=95)
    elif ext == ".png":
        image.save(destination_path)
    else:
        image.save(destination_path, format="PNG")


# ============================================================
# AUGMENTATION MODE
# Only runs with explicit --augment argument.
# ============================================================

def run_augmentation():
    print("=" * 65)
    print("BLENDBREAKER AUGMENTATION MODE")
    print("Explicit --augment flag detected.")
    print("=" * 65)

    required = [
        IMAGE_DIR,
        DETECTION_LABEL_DIR,
        SEGMENTATION_LABEL_DIR,
        *[DATASET_ROOT / name for name in GT_FOLDERS],
    ]

    missing = [folder for folder in required if not folder.is_dir()]

    if missing:
        print("ERROR: Required folders missing:")
        for folder in missing:
            print(f"  {folder}")
        return 1

    # Never overwrite an existing augmented dataset.
    if OUTPUT_ROOT.exists() and any(OUTPUT_ROOT.iterdir()):
        print("\nSAFETY STOP: augmented folder already contains data.")
        print(f"Existing folder: {OUTPUT_ROOT}")
        print("No files were written or changed.")
        print("Augmentation cancelled to protect existing results.")
        return 1

    images = list_files(IMAGE_DIR, IMAGE_EXTENSIONS)

    if not images:
        print("ERROR: No original images found.")
        return 1

    detection = {
        p.stem.lower(): p
        for p in DETECTION_LABEL_DIR.glob("*.txt")
    }
    segmentation = {
        p.stem.lower(): p
        for p in SEGMENTATION_LABEL_DIR.glob("*.txt")
    }
    mask_indexes = {
        name: find_files_by_stem(DATASET_ROOT / name, MASK_EXTENSIONS)
        for name in GT_FOLDERS
    }

    errors = []

    for image in images:
        stem = image.stem.lower()

        if stem not in detection:
            errors.append(f"Missing detection label: {image.name}")

        if stem not in segmentation:
            errors.append(f"Missing segmentation label: {image.name}")

        for folder_name, index in mask_indexes.items():
            try:
                match = find_mask(stem, index)
            except RuntimeError as exc:
                errors.append(str(exc))
                continue

            if match is None:
                errors.append(
                    f"Missing {folder_name} mask for {image.name}"
                )

    if errors:
        print(f"ERROR: {len(errors)} input matching problem(s).")
        for error in errors[:30]:
            print("  " + error)
        print("No augmentation started.")
        return 1

    variants = [
        ("hflip", True, False),
        ("photo", False, True),
        ("hflip_photo", True, True),
    ]

    output_images = OUTPUT_ROOT / "images"
    output_gt_dirs = {
        name: OUTPUT_ROOT / name for name in GT_FOLDERS
    }
    output_detection = OUTPUT_ROOT / "detection" / "labels"
    output_segmentation = OUTPUT_ROOT / "segmentation" / "labels"

    for folder in [
        output_images,
        *output_gt_dirs.values(),
        output_detection,
        output_segmentation,
    ]:
        folder.mkdir(parents=True, exist_ok=True)

    manifest_rows = []
    completed = 0
    total = len(images) * len(variants)

    for number, image in enumerate(images, start=1):
        stem = image.stem.lower()

        matched_masks = {
            name: find_mask(stem, index)
            for name, index in mask_indexes.items()
        }

        for variant, flip_x, adjust_photo in variants:
            output_stem = f"{image.stem}_{variant}"
            output_image = output_images / (
                output_stem + image.suffix.lower()
            )

            save_augmented_image(
                image, output_image, flip_x, adjust_photo
            )

            for folder_name, source_mask in matched_masks.items():
                destination_mask = output_gt_dirs[folder_name] / (
                    output_stem + source_mask.suffix.lower()
                )
                save_mask(source_mask, destination_mask, flip_x)

            transform_yolo_label(
                detection[stem],
                output_detection / f"{output_stem}.txt",
                flip_x,
                "detection",
            )

            transform_yolo_label(
                segmentation[stem],
                output_segmentation / f"{output_stem}.txt",
                flip_x,
                "segmentation",
            )

            manifest_rows.append({
                "original_image": image.name,
                "augmented_image": output_image.name,
                "variant": variant,
                "horizontal_flip": flip_x,
                "brightness_contrast": adjust_photo,
            })

            completed += 1

        if number % 100 == 0 or number == len(images):
            print(
                f"Processed {number}/{len(images)} originals; "
                f"created {completed}/{total} augmented images..."
            )

    with (OUTPUT_ROOT / "augmentation_manifest.csv").open(
        "w", newline="", encoding="utf-8-sig"
    ) as file:
        fields = [
            "original_image",
            "augmented_image",
            "variant",
            "horizontal_flip",
            "brightness_contrast",
        ]
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(manifest_rows)

    print("\nAUGMENTATION COMPLETE")
    print(f"Original images: {len(images)}")
    print(f"Augmented images created: {completed}")
    print(f"Output folder: {OUTPUT_ROOT}")
    print("Original data was not modified.")

    return 0


# ============================================================
# VERIFICATION MODE
# DEFAULT MODE. NEVER RUNS AUGMENTATION.
# ============================================================

def validate_label(path, label_type):
    errors = []

    try:
        content = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return [f"Unreadable label: {exc}"]

    if not content.strip():
        return ["Empty label file"]

    for line_number, line in enumerate(content.splitlines(), start=1):
        if not line.strip():
            continue

        parts = line.split()

        try:
            if len(parts) < 2:
                raise ValueError("Missing class or coordinates")

            class_id = float(parts[0])

            if (
                not math.isfinite(class_id)
                or class_id < 0
                or not class_id.is_integer()
            ):
                raise ValueError("Class ID must be a non-negative integer")

            coords = [float(value) for value in parts[1:]]

            if not all(math.isfinite(value) for value in coords):
                raise ValueError("Non-finite coordinate")

            if any(value < 0 or value > 1 for value in coords):
                raise ValueError("Coordinate outside [0, 1]")

            if label_type == "detection":
                if len(coords) != 4:
                    raise ValueError(
                        f"Expected 4 box coordinates, got {len(coords)}"
                    )

                xc, yc, width, height = coords

                if width <= 0 or height <= 0:
                    raise ValueError("Box width/height must be positive")

                if (
                    xc - width / 2 < -1e-6
                    or xc + width / 2 > 1 + 1e-6
                    or yc - height / 2 < -1e-6
                    or yc + height / 2 > 1 + 1e-6
                ):
                    raise ValueError("Bounding box extends outside image")

            elif label_type == "segmentation":
                if len(coords) < 6 or len(coords) % 2:
                    raise ValueError(
                        "Polygon needs at least 3 coordinate pairs"
                    )

        except (ValueError, OverflowError) as exc:
            errors.append(f"Line {line_number}: {exc}")

    return errors


def run_verification():
    print("=" * 65)
    print("BLENDBREAKER AUGMENTED DATASET VERIFICATION")
    print("READ-ONLY MODE: augmentation will NOT run.")
    print("=" * 65)

    if not OUTPUT_ROOT.is_dir():
        print(f"ERROR: Augmented folder not found:\n{OUTPUT_ROOT}")
        return 1

    image_dir = OUTPUT_ROOT / "images"
    detection_dir = OUTPUT_ROOT / "detection" / "labels"
    segmentation_dir = OUTPUT_ROOT / "segmentation" / "labels"
    manifest_path = OUTPUT_ROOT / "augmentation_manifest.csv"

    required = [
        image_dir,
        detection_dir,
        segmentation_dir,
        *[OUTPUT_ROOT / name for name in GT_FOLDERS],
    ]

    missing = [folder for folder in required if not folder.is_dir()]

    if missing:
        print("ERROR: Required augmented folders missing:")
        for folder in missing:
            print(f"  {folder}")
        print("No files were modified.")
        return 1

    images = list_files(image_dir, IMAGE_EXTENSIONS)

    detection = {
        p.stem.lower(): p
        for p in list_files(detection_dir, {".txt"})
    }
    segmentation = {
        p.stem.lower(): p
        for p in list_files(segmentation_dir, {".txt"})
    }
    masks = {
        name: {
            p.stem.lower(): p
            for p in list_files(OUTPUT_ROOT / name, MASK_EXTENSIONS)
        }
        for name in GT_FOLDERS
    }

    manifest_rows = []

    if manifest_path.is_file():
        try:
            with manifest_path.open(
                "r", newline="", encoding="utf-8-sig"
            ) as file:
                manifest_rows = list(csv.DictReader(file))
        except (OSError, csv.Error) as exc:
            print(f"WARNING: Could not read manifest: {exc}")
    else:
        print("WARNING: augmentation_manifest.csv not found")

    manifest_names = {
        row.get("augmented_image", "").lower()
        for row in manifest_rows
        if row.get("augmented_image")
    }

    issue_counts = {
        "missing_detection": 0,
        "missing_segmentation": 0,
        "missing_masks": 0,
        "unreadable_images": 0,
        "dimension_mismatches": 0,
        "invalid_detection": 0,
        "invalid_segmentation": 0,
        "missing_manifest_entries": 0,
    }

    report_rows = []

    for index, image in enumerate(images, start=1):
        stem = image.stem.lower()
        issues = []
        image_size = None

        try:
            with Image.open(image) as img:
                img.verify()

            with Image.open(image) as img:
                image_size = img.size

        except (OSError, ValueError, UnidentifiedImageError) as exc:
            issues.append(f"UNREADABLE_IMAGE: {exc}")
            issue_counts["unreadable_images"] += 1

        det = detection.get(stem)

        if det is None:
            issues.append("MISSING_DETECTION_LABEL")
            issue_counts["missing_detection"] += 1
        else:
            errors = validate_label(det, "detection")
            if errors:
                issues.extend("DETECTION: " + error for error in errors)
                issue_counts["invalid_detection"] += 1

        seg = segmentation.get(stem)

        if seg is None:
            issues.append("MISSING_SEGMENTATION_LABEL")
            issue_counts["missing_segmentation"] += 1
        else:
            errors = validate_label(seg, "segmentation")
            if errors:
                issues.extend("SEGMENTATION: " + error for error in errors)
                issue_counts["invalid_segmentation"] += 1

        for folder_name in GT_FOLDERS:
            mask = masks[folder_name].get(stem)

            if mask is None:
                issues.append(f"MISSING_{folder_name}_MASK")
                issue_counts["missing_masks"] += 1
                continue

            try:
                with Image.open(mask) as img:
                    img.verify()

                with Image.open(mask) as img:
                    mask_size = img.size

                if image_size is not None and mask_size != image_size:
                    issues.append(
                        f"{folder_name}_DIMENSION_MISMATCH: "
                        f"image={image_size}, mask={mask_size}"
                    )
                    issue_counts["dimension_mismatches"] += 1

            except (OSError, ValueError, UnidentifiedImageError) as exc:
                issues.append(f"UNREADABLE_{folder_name}_MASK: {exc}")
                issue_counts["missing_masks"] += 1

        if image.name.lower() not in manifest_names:
            issues.append("MISSING_MANIFEST_ENTRY")
            issue_counts["missing_manifest_entries"] += 1

        report_rows.append({
            "image_filename": image.name,
            "status": "PASS" if not issues else "CHECK",
            "issues": " | ".join(issues),
            "width": image_size[0] if image_size else "",
            "height": image_size[1] if image_size else "",
        })

        if index % 500 == 0 or index == len(images):
            print(f"Verified {index}/{len(images)} augmented images...")

    counts = {
        "images": len(images),
        "detection_labels": len(detection),
        "segmentation_labels": len(segmentation),
        "manifest_entries": len(manifest_rows),
    }

    for name in GT_FOLDERS:
        counts[name] = len(masks[name])

    image_stems = {p.stem.lower() for p in images}

    extra_counts = {
        "detection_labels": len(set(detection) - image_stems),
        "segmentation_labels": len(set(segmentation) - image_stems),
    }

    for name in GT_FOLDERS:
        extra_counts[name] = len(set(masks[name]) - image_stems)

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    csv_report = REPORT_DIR / "augmented_dataset_validation.csv"
    summary_report = (
        REPORT_DIR / "augmented_dataset_validation_summary.txt"
    )

    with csv_report.open(
        "w", newline="", encoding="utf-8-sig"
    ) as file:
        fields = [
            "image_filename", "status", "issues", "width", "height"
        ]
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(report_rows)

    passed = sum(
        row["status"] == "PASS"
        for row in report_rows
    )

    summary = [
        "BLENDBREAKER AUGMENTED DATASET VERIFICATION",
        "=" * 65,
    ]

    summary.extend(
        f"{name}: {count}"
        for name, count in counts.items()
    )

    summary.extend([
        "",
        f"Images passing all checks: {passed}/{len(report_rows)}",
        f"Images requiring review: {len(report_rows) - passed}",
        "",
        "Issue counts:",
    ])

    summary.extend(
        f"  {name}: {count}"
        for name, count in issue_counts.items()
    )

    summary.extend([
        "",
        "Extra files without matching image stems:",
    ])

    summary.extend(
        f"  {name}: {count}"
        for name, count in extra_counts.items()
    )

    summary.extend([
        "",
        f"CSV report: {csv_report}",
        f"Summary report: {summary_report}",
        "",
        "Read-only verification. No dataset files were modified.",
    ])

    summary_report.write_text(
        "\n".join(summary),
        encoding="utf-8",
    )

    print("\n" + "=" * 65)
    print("VERIFICATION COMPLETE")
    print("=" * 65)

    for name, count in counts.items():
        print(f"{name}: {count}")

    print(f"\nImages passing all checks: {passed}/{len(report_rows)}")
    print(f"Images requiring review: {len(report_rows) - passed}")

    print("\nIssue counts:")
    for name, count in issue_counts.items():
        print(f"  {name}: {count}")

    print(f"\nCSV report: {csv_report}")
    print(f"Summary: {summary_report}")
    print("No files were modified.")

    return 0


# ============================================================
# ENTRY POINT
# DEFAULT = VERIFY ONLY
# ============================================================

if __name__ == "__main__":
    if "--augment" in sys.argv[1:]:
        sys.exit(run_augmentation())
    else:
        sys.exit(run_verification())
