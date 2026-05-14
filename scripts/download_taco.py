"""
Download TACO dataset va merge vao dataset hien tai.
TACO (Trash Annotations in Context) - anh rac thai thuc te ngoai troi.
Map 28 lop TACO -> 6 lop: BIODEGRADABLE, CARDBOARD, GLASS, METAL, PAPER, PLASTIC
"""

import os
import sys
import shutil
import random
import json
import glob
import argparse
from pathlib import Path


# Mapping TACO categories -> 6 lop
# TACO category names (from TACO dataset annotations)
TACO_TO_CLASS = {
    # PLASTIC (class 5)
    "Plastic bag & wrapper": 5,
    "Plastic bottle": 5,
    "Plastic container": 5,
    "Plastic cup": 5,
    "Plastic lid": 5,
    "Plastic straw": 5,
    "Plastic utensils": 5,
    "Styrofoam piece": 5,
    "Plastic film": 5,
    "Six pack rings": 5,
    "Spread tub": 5,
    "Tupperware": 5,
    "Disposable plastic cup": 5,
    "Other plastic": 5,
    "Polypropylene bag": 5,
    "Single-use carrier bag": 5,
    "Garbage bag": 5,
    "Plastic gloves": 5,
    "Squeezable tube": 5,
    "Carded blister pack": 5,
    "Crisp packet": 5,
    "Foam cup": 5,
    "Foam food container": 5,
    "Plastic bottle cap": 5,
    "Wrapping paper": 5,  # Often plastic-coated

    # METAL (class 3)
    "Aluminium foil": 3,
    "Metal bottle cap": 3,
    "Drink can": 3,
    "Food can": 3,
    "Metal lid": 3,
    "Pop tab": 3,
    "Scrap metal": 3,
    "Tin can": 3,
    "Aerosol": 3,
    "Other metal": 3,

    # PAPER (class 4)
    "Paper": 4,
    "Magazine paper": 4,
    "Newspaper": 4,
    "Paper bag": 4,
    "Tissues": 4,
    "Receipts": 4,
    "Paper straw": 4,
    "Normal paper": 4,
    "Wrapping paper": 4,
    "Other paper": 4,

    # CARDBOARD (class 1)
    "Cardboard": 1,
    "Corrugated carton": 1,
    "Egg carton": 1,
    "Drink carton": 1,
    "Meal carton": 1,
    "Pizza box": 1,
    "Toilet tube": 1,
    "Other carton": 1,

    # GLASS (class 2)
    "Glass bottle": 2,
    "Glass jar": 2,
    "Broken glass": 2,
    "Glass cup": 2,
    "Other glass": 2,

    # BIODEGRADABLE (class 0)
    "Food waste": 0,
    "Rope & strings": 0,
    "Shoe": 0,
    "Wood": 0,
    "Leaf": 0,
    "Cotton": 0,
    "Cigarette": 0,

    # Catch-all
    "Unlabeled litter": 5,  # Default to plastic (most common)
    "Other": 5,
}

# For TACO YOLO format datasets that use numeric class IDs
# This maps the numeric TACO class IDs to our 6 classes
TACO_ID_TO_CLASS = {
    0: 3,   # Aluminium foil -> METAL
    1: 0,   # Cigarette -> BIODEGRADABLE
    2: 5,   # Clear plastic bottle -> PLASTIC
    3: 3,   # Drink can -> METAL
    4: 2,   # Glass bottle -> GLASS
    5: 5,   # Plastic bag & wrapper -> PLASTIC
    6: 5,   # Plastic bottle cap -> PLASTIC
    7: 5,   # Plastic cup -> PLASTIC
    8: 5,   # Plastic lid -> PLASTIC
    9: 5,   # Plastic straw -> PLASTIC
    10: 5,  # Plastic utensils -> PLASTIC
    11: 5,  # Polypropylene bag -> PLASTIC
    12: 3,  # Pop tab -> METAL
    13: 5,  # Single-use carrier bag -> PLASTIC
    14: 5,  # Spread tub -> PLASTIC
    15: 5,  # Styrofoam piece -> PLASTIC
    16: 5,  # Unlabeled litter -> PLASTIC
    17: 5,  # Other plastic -> PLASTIC
    18: 4,  # Paper -> PAPER
    19: 1,  # Cardboard -> CARDBOARD
    20: 3,  # Metal lid -> METAL
    21: 5,  # Squeezable tube -> PLASTIC
    22: 5,  # Carded blister pack -> PLASTIC
    23: 5,  # Other plastic wrapper -> PLASTIC
    24: 5,  # Crisp packet -> PLASTIC
    25: 4,  # Magazine paper -> PAPER
    26: 4,  # Tissues -> PAPER
    27: 5,  # Garbage bag -> PLASTIC
}


def convert_taco_labels(taco_labels_dir, output_labels_dir):
    """Convert TACO labels to our 6-class format."""
    os.makedirs(output_labels_dir, exist_ok=True)
    converted = 0
    skipped = 0

    label_files = glob.glob(os.path.join(taco_labels_dir, "*.txt"))
    for label_file in label_files:
        new_lines = []
        with open(label_file, "r") as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) < 5:
                    continue
                old_class = int(parts[0])
                if old_class in TACO_ID_TO_CLASS:
                    new_class = TACO_ID_TO_CLASS[old_class]
                    new_lines.append(f"{new_class} {' '.join(parts[1:])}")

        if new_lines:
            out_path = os.path.join(output_labels_dir, os.path.basename(label_file))
            with open(out_path, "w") as f:
                f.write("\n".join(new_lines) + "\n")
            converted += 1
        else:
            skipped += 1

    return converted, skipped


def merge_datasets(taco_dir, existing_data_dir, output_dir, val_ratio=0.2):
    """Merge TACO images/labels into existing dataset."""
    print("\n=== Merging TACO into existing dataset ===")

    # Output structure
    for split in ["train", "valid"]:
        os.makedirs(os.path.join(output_dir, split, "images"), exist_ok=True)
        os.makedirs(os.path.join(output_dir, split, "labels"), exist_ok=True)

    # Copy existing dataset first
    total_copied = 0
    for split in ["train", "valid", "test"]:
        src_img_dir = os.path.join(existing_data_dir, split, "images")
        src_lbl_dir = os.path.join(existing_data_dir, split, "labels")

        if split == "test":
            # Keep test set separate - copy to output test dir
            dst_split = "test"
            os.makedirs(os.path.join(output_dir, dst_split, "images"), exist_ok=True)
            os.makedirs(os.path.join(output_dir, dst_split, "labels"), exist_ok=True)
        else:
            dst_split = split

        dst_img_dir = os.path.join(output_dir, dst_split, "images")
        dst_lbl_dir = os.path.join(output_dir, dst_split, "labels")

        if os.path.exists(src_img_dir):
            for img in os.listdir(src_img_dir):
                src = os.path.join(src_img_dir, img)
                dst = os.path.join(dst_img_dir, img)
                if not os.path.exists(dst):
                    shutil.copy2(src, dst)
                    total_copied += 1

        if os.path.exists(src_lbl_dir):
            for lbl in os.listdir(src_lbl_dir):
                src = os.path.join(src_lbl_dir, lbl)
                dst = os.path.join(dst_lbl_dir, lbl)
                if not os.path.exists(dst):
                    shutil.copy2(src, dst)

    print(f"  Copied {total_copied} existing images")

    # Convert and merge TACO labels
    print("  Converting TACO labels to 6-class format...")
    temp_labels = os.path.join(output_dir, "_temp_taco_labels")

    # Find TACO structure (can be train/labels or just labels/)
    taco_splits = []
    for split_name in ["train", "valid", "test"]:
        lbl_dir = os.path.join(taco_dir, split_name, "labels")
        img_dir = os.path.join(taco_dir, split_name, "images")
        if os.path.exists(lbl_dir) and os.path.exists(img_dir):
            taco_splits.append((split_name, img_dir, lbl_dir))

    # Also check flat structure
    if not taco_splits:
        lbl_dir = os.path.join(taco_dir, "labels")
        img_dir = os.path.join(taco_dir, "images")
        if os.path.exists(lbl_dir) and os.path.exists(img_dir):
            taco_splits.append(("all", img_dir, lbl_dir))

    taco_total = 0
    for split_name, img_dir, lbl_dir in taco_splits:
        converted, skipped = convert_taco_labels(lbl_dir, temp_labels)
        print(f"  TACO {split_name}: converted {converted}, skipped {skipped}")

        # Get list of converted label files and their images
        converted_labels = os.listdir(temp_labels)
        image_exts = [".jpg", ".jpeg", ".png", ".bmp"]

        pairs = []
        for lbl_name in converted_labels:
            base = os.path.splitext(lbl_name)[0]
            for ext in image_exts:
                img_path = os.path.join(img_dir, base + ext)
                if os.path.exists(img_path):
                    pairs.append((img_path, os.path.join(temp_labels, lbl_name)))
                    break

        # Split into train/valid
        random.shuffle(pairs)
        val_count = int(len(pairs) * val_ratio)
        val_pairs = pairs[:val_count]
        train_pairs = pairs[val_count:]

        # Copy to merged dataset with prefix to avoid name conflicts
        prefix = "taco_"
        for pair_list, split in [(train_pairs, "train"), (val_pairs, "valid")]:
            for img_path, lbl_path in pair_list:
                img_name = prefix + os.path.basename(img_path)
                lbl_name = prefix + os.path.basename(lbl_path)

                shutil.copy2(img_path, os.path.join(output_dir, split, "images", img_name))
                shutil.copy2(lbl_path, os.path.join(output_dir, split, "labels", lbl_name))
                taco_total += 1

        # Clean up temp
        shutil.rmtree(temp_labels, ignore_errors=True)

    print(f"  Added {taco_total} TACO images to merged dataset")

    # Count final dataset
    for split in ["train", "valid", "test"]:
        img_dir = os.path.join(output_dir, split, "images")
        if os.path.exists(img_dir):
            count = len(os.listdir(img_dir))
            print(f"  Final {split}: {count} images")


def download_taco_from_github(output_dir):
    """Download TACO dataset from GitHub releases."""
    try:
        import requests
    except ImportError:
        os.system(f"{sys.executable} -m pip install requests")
        import requests

    print("Downloading TACO dataset...")
    print("(TACO - Trash Annotations in Context)")

    taco_dir = os.path.join(output_dir, "TACO")
    os.makedirs(taco_dir, exist_ok=True)

    # Clone TACO repo (annotations only, images downloaded separately)
    annotations_url = "https://raw.githubusercontent.com/pedropro/TACO/master/data/annotations.json"

    print(f"  Downloading annotations from GitHub...")
    resp = requests.get(annotations_url, timeout=60)
    if resp.status_code != 200:
        print(f"  Failed to download annotations: {resp.status_code}")
        print("  Trying alternative: Kaggle TACO YOLO format...")
        return download_taco_kaggle(output_dir)

    annotations_path = os.path.join(taco_dir, "annotations.json")
    with open(annotations_path, "wb") as f:
        f.write(resp.content)

    # Parse annotations and download images
    annotations = json.loads(resp.content)
    images = annotations["images"]
    anns = annotations["annotations"]
    categories = {c["id"]: c["name"] for c in annotations["categories"]}

    print(f"  Found {len(images)} images, {len(anns)} annotations")
    print(f"  Categories: {len(categories)}")

    # Create YOLO format
    img_dir = os.path.join(taco_dir, "images")
    lbl_dir = os.path.join(taco_dir, "labels")
    os.makedirs(img_dir, exist_ok=True)
    os.makedirs(lbl_dir, exist_ok=True)

    # Build image_id -> annotations mapping
    img_anns = {}
    for ann in anns:
        img_id = ann["image_id"]
        if img_id not in img_anns:
            img_anns[img_id] = []
        img_anns[img_id].append(ann)

    downloaded = 0
    failed = 0
    for i, img_info in enumerate(images):
        img_url = img_info.get("flickr_url") or img_info.get("coco_url", "")
        img_id = img_info["id"]
        img_w = img_info["width"]
        img_h = img_info["height"]
        filename = f"taco_{img_id:06d}.jpg"

        if not img_url:
            failed += 1
            continue

        img_path = os.path.join(img_dir, filename)
        if not os.path.exists(img_path):
            try:
                img_resp = requests.get(img_url, timeout=30)
                if img_resp.status_code == 200:
                    with open(img_path, "wb") as f:
                        f.write(img_resp.content)
                else:
                    failed += 1
                    continue
            except Exception:
                failed += 1
                continue

        # Convert annotations to YOLO format
        if img_id in img_anns:
            label_lines = []
            for ann in img_anns[img_id]:
                cat_name = categories.get(ann["category_id"], "Other")
                if cat_name in TACO_TO_CLASS:
                    new_class = TACO_TO_CLASS[cat_name]
                else:
                    new_class = 5  # Default PLASTIC

                # COCO bbox: [x, y, width, height] -> YOLO: [x_center, y_center, w, h] normalized
                bbox = ann["bbox"]
                x_center = (bbox[0] + bbox[2] / 2) / img_w
                y_center = (bbox[1] + bbox[3] / 2) / img_h
                w = bbox[2] / img_w
                h = bbox[3] / img_h

                # Clamp to [0, 1]
                x_center = max(0, min(1, x_center))
                y_center = max(0, min(1, y_center))
                w = max(0, min(1, w))
                h = max(0, min(1, h))

                label_lines.append(f"{new_class} {x_center:.6f} {y_center:.6f} {w:.6f} {h:.6f}")

            if label_lines:
                lbl_path = os.path.join(lbl_dir, filename.replace(".jpg", ".txt"))
                with open(lbl_path, "w") as f:
                    f.write("\n".join(label_lines) + "\n")

        downloaded += 1
        if (i + 1) % 100 == 0:
            print(f"  Progress: {i + 1}/{len(images)} ({downloaded} ok, {failed} failed)")

    print(f"  Download complete: {downloaded} images, {failed} failed")
    return taco_dir


def download_taco_kaggle(output_dir):
    """Download TACO YOLO format from Kaggle."""
    print("  Downloading TACO YOLO format from Kaggle...")
    print("  (Requires kaggle CLI: pip install kaggle)")
    print("  (Requires ~/.kaggle/kaggle.json API token)")

    taco_dir = os.path.join(output_dir, "TACO-kaggle")

    try:
        os.system(
            f'{sys.executable} -m pip install kaggle -q'
        )
        import kaggle
        kaggle.api.authenticate()
        kaggle.api.dataset_download_files(
            "vencerlanz09/taco-dataset-yolo-format",
            path=taco_dir,
            unzip=True,
        )
        print(f"  Downloaded to: {taco_dir}")
        return taco_dir
    except Exception as e:
        print(f"  Kaggle download failed: {e}")
        print("\n  === MANUAL DOWNLOAD INSTRUCTIONS ===")
        print("  1. Go to: https://www.kaggle.com/datasets/vencerlanz09/taco-dataset-yolo-format")
        print("  2. Download and extract to:")
        print(f"     {taco_dir}")
        print("  3. Run this script again with --taco-dir flag")
        return None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Download TACO dataset and merge with existing data")
    parser.add_argument("--taco-dir", type=str, default=None,
                        help="Path to already-downloaded TACO dataset (skip download)")
    parser.add_argument("--source", type=str, default="github",
                        choices=["github", "kaggle"],
                        help="Download source: github (original) or kaggle (YOLO format)")
    parser.add_argument("--output", type=str, default=None,
                        help="Output directory for merged dataset")
    args = parser.parse_args()

    ai_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    existing_data_dir = os.path.join(ai_dir, "data")

    if args.output is None:
        output_dir = os.path.join(ai_dir, "data_merged")
    else:
        output_dir = args.output

    print("=" * 60)
    print("TACO Dataset Downloader & Merger")
    print("=" * 60)

    # Step 1: Get TACO dataset
    if args.taco_dir:
        taco_dir = args.taco_dir
        print(f"Using existing TACO dataset at: {taco_dir}")
    else:
        download_dir = os.path.join(ai_dir, "data_taco")
        os.makedirs(download_dir, exist_ok=True)

        if args.source == "kaggle":
            taco_dir = download_taco_kaggle(download_dir)
        else:
            taco_dir = download_taco_from_github(download_dir)

    if taco_dir is None:
        print("\nFailed to get TACO dataset. Please download manually.")
        sys.exit(1)

    # Step 2: Merge datasets
    merge_datasets(taco_dir, existing_data_dir, output_dir)

    # Step 3: Update data.yaml
    data_yaml_path = os.path.join(ai_dir, "data.yaml")
    abs_output = os.path.abspath(output_dir).replace("\\", "/")
    yaml_content = f"""path: {abs_output}
train: train/images
val: valid/images
test: test/images

nc: 6
names:
  0: BIODEGRADABLE
  1: CARDBOARD
  2: GLASS
  3: METAL
  4: PAPER
  5: PLASTIC
"""
    with open(data_yaml_path, "w") as f:
        f.write(yaml_content)
    print(f"\nUpdated data.yaml -> {data_yaml_path}")

    print("\n" + "=" * 60)
    print("Done! Next steps:")
    print("  1. cd AI/scripts")
    print("  2. python train.py")
    print("=" * 60)
