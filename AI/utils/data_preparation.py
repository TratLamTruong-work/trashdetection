import os
import shutil
import random
from pathlib import Path

def split_dataset(source_images_dir, source_labels_dir, output_dir, train_ratio=0.8):
    os.makedirs(f"{output_dir}/images/train", exist_ok=True)
    os.makedirs(f"{output_dir}/images/val", exist_ok=True)
    os.makedirs(f"{output_dir}/labels/train", exist_ok=True)
    os.makedirs(f"{output_dir}/labels/val", exist_ok=True)

    image_files = [f for f in os.listdir(source_images_dir) if f.endswith(('.jpg', '.jpeg', '.png'))]

    random.shuffle(image_files)

    split_idx = int(len(image_files) * train_ratio)
    train_files = image_files[:split_idx]
    val_files = image_files[split_idx:]

    for img_file in train_files:
        base_name = os.path.splitext(img_file)[0]
        label_file = f"{base_name}.txt"

        shutil.copy(
            os.path.join(source_images_dir, img_file),
            f"{output_dir}/images/train/{img_file}"
        )

        label_path = os.path.join(source_labels_dir, label_file)
        if os.path.exists(label_path):
            shutil.copy(
                label_path,
                f"{output_dir}/labels/train/{label_file}"
            )

    for img_file in val_files:
        base_name = os.path.splitext(img_file)[0]
        label_file = f"{base_name}.txt"

        shutil.copy(
            os.path.join(source_images_dir, img_file),
            f"{output_dir}/images/val/{img_file}"
        )

        label_path = os.path.join(source_labels_dir, label_file)
        if os.path.exists(label_path):
            shutil.copy(
                label_path,
                f"{output_dir}/labels/val/{label_file}"
            )

    print(f"Dataset split completed!")
    print(f"Training images: {len(train_files)}")
    print(f"Validation images: {len(val_files)}")

if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='Split dataset into train/val')
    parser.add_argument('--images', type=str, required=True, help='Source images directory')
    parser.add_argument('--labels', type=str, required=True, help='Source labels directory')
    parser.add_argument('--output', type=str, default='../data', help='Output directory')
    parser.add_argument('--ratio', type=float, default=0.8, help='Train ratio')

    args = parser.parse_args()

    split_dataset(args.images, args.labels, args.output, args.ratio)
