import cv2
import numpy as np
import albumentations as A
import os
from pathlib import Path

def get_augmentation_pipeline():
    return A.Compose([
        A.HorizontalFlip(p=0.5),
        A.RandomBrightnessContrast(p=0.3),
        A.RandomGamma(p=0.3),
        A.HueSaturationValue(p=0.3),
        A.GaussNoise(p=0.2),
        A.Blur(blur_limit=3, p=0.2),
        A.MotionBlur(p=0.2),
        A.RandomRotate90(p=0.3),
        A.Affine(
            scale=(0.8, 1.2),
            translate_percent=(-0.1, 0.1),
            rotate=(-15, 15),
            shear=(-5, 5),
            p=0.5
        ),
    ], bbox_params=A.BboxParams(
        format='yolo',
        label_fields=['class_labels']
    ))

def augment_image(image_path, label_path, output_dir, num_augmentations=5):
    img = cv2.imread(image_path)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    bboxes = []
    class_labels = []

    with open(label_path, 'r') as f:
        for line in f.readlines():
            parts = line.strip().split()
            class_id = int(parts[0])
            x_center, y_center, width, height = map(float, parts[1:5])
            bboxes.append([x_center, y_center, width, height])
            class_labels.append(class_id)

    transform = get_augmentation_pipeline()

    base_name = Path(image_path).stem

    for i in range(num_augmentations):
        try:
            transformed = transform(
                image=img,
                bboxes=bboxes,
                class_labels=class_labels
            )

            aug_img = transformed['image']
            aug_bboxes = transformed['bboxes']
            aug_labels = transformed['class_labels']

            aug_img_bgr = cv2.cvtColor(aug_img, cv2.COLOR_RGB2BGR)
            aug_img_path = os.path.join(output_dir, 'images', f"{base_name}_aug_{i}.jpg")
            cv2.imwrite(aug_img_path, aug_img_bgr)

            aug_label_path = os.path.join(output_dir, 'labels', f"{base_name}_aug_{i}.txt")
            with open(aug_label_path, 'w') as f:
                for bbox, label in zip(aug_bboxes, aug_labels):
                    f.write(f"{label} {' '.join(map(str, bbox))}\n")

        except Exception as e:
            print(f"Error augmenting {base_name}: {e}")

def augment_dataset(images_dir, labels_dir, output_dir, num_augmentations=5):
    os.makedirs(os.path.join(output_dir, 'images'), exist_ok=True)
    os.makedirs(os.path.join(output_dir, 'labels'), exist_ok=True)

    image_files = [f for f in os.listdir(images_dir) if f.endswith(('.jpg', '.jpeg', '.png'))]

    for img_file in image_files:
        base_name = os.path.splitext(img_file)[0]
        label_file = f"{base_name}.txt"

        img_path = os.path.join(images_dir, img_file)
        label_path = os.path.join(labels_dir, label_file)

        if os.path.exists(label_path):
            print(f"Augmenting {img_file}...")
            augment_image(img_path, label_path, output_dir, num_augmentations)

    print(f"Augmentation completed! Augmented images saved to {output_dir}")

if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='Augment dataset')
    parser.add_argument('--images', type=str, required=True, help='Images directory')
    parser.add_argument('--labels', type=str, required=True, help='Labels directory')
    parser.add_argument('--output', type=str, required=True, help='Output directory')
    parser.add_argument('--num', type=int, default=5, help='Number of augmentations per image')

    args = parser.parse_args()

    augment_dataset(args.images, args.labels, args.output, args.num)
