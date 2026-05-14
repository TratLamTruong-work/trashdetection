from ultralytics import YOLO
import os
import argparse


def train_model(resume=False, model_size="m"):
    # Model selection
    model_variants = {
        "n": "yolov8n.pt",  # Nano - fastest, least accurate
        "s": "yolov8s.pt",  # Small
        "m": "yolov8m.pt",  # Medium - best balance for RTX 4060
        "l": "yolov8l.pt",  # Large - may need batch 16
    }

    model_name = model_variants.get(model_size, "yolov8m.pt")

    if resume:
        # Resume from last checkpoint
        runs_dir = os.path.join(os.path.dirname(__file__), "runs", "detect")
        last_weight = os.path.join(runs_dir, "trash_detection_v5", "weights", "last.pt")
        if os.path.exists(last_weight):
            print(f"Resuming from: {last_weight}")
            model = YOLO(last_weight)
        else:
            print(f"No checkpoint found, starting fresh with {model_name}")
            model = YOLO(model_name)
    else:
        model = YOLO(model_name)

    data_yaml = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data.yaml')

    # Batch size based on model size and 8GB VRAM
    batch_sizes = {"n": 32, "s": 16, "m": 8, "l": 4}
    batch = batch_sizes.get(model_size, 8)

    results = model.train(
        data=data_yaml,
        epochs=200,
        imgsz=640,
        batch=batch,
        name='trash_detection_v5',
        patience=50,
        save=True,
        save_period=25,       # Save checkpoint every 25 epochs
        device='0',
        workers=4,            # Increase workers for faster data loading

        # Optimizer - AdamW with lower lr for better convergence
        optimizer='AdamW',
        lr0=0.001,            # Lower initial lr (was 0.002)
        lrf=0.01,
        momentum=0.937,
        weight_decay=0.0005,
        warmup_epochs=5,
        warmup_momentum=0.8,
        warmup_bias_lr=0.05,

        # Loss weights
        box=7.5,
        cls=1.5,              # Increase cls loss weight (was 1.0) for better classification
        dfl=1.5,

        # Data augmentation - aggressive for better generalization
        mosaic=1.0,
        mixup=0.2,            # Increase (was 0.15)
        copy_paste=0.2,       # Increase (was 0.1)
        augment=True,
        hsv_h=0.015,
        hsv_s=0.7,
        hsv_v=0.4,
        degrees=15.0,         # More rotation (was 10)
        translate=0.15,       # More translation (was 0.1)
        scale=0.5,
        shear=2.0,
        perspective=0.0001,   # Slight perspective (was 0)
        flipud=0.1,           # Enable vertical flip (was 0)
        fliplr=0.5,
        erasing=0.1,          # Random erasing augmentation

        # Validation
        iou=0.7,
        max_det=300,

        # Performance
        amp=True,             # Mixed precision for faster training
        cache='disk',         # Cache to disk (RAM too large for 10K+ images)
        cos_lr=True,          # Cosine learning rate scheduler
        close_mosaic=20,      # Disable mosaic for last 20 epochs
        overlap_mask=True,

        # Logging
        plots=True,
        verbose=True,
    )

    print("\n" + "=" * 60)
    print("Training completed!")
    print(f"Best model: {results.save_dir}/weights/best.pt")
    print("=" * 60)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Train YOLOv8 Trash Detection')
    parser.add_argument('--resume', action='store_true', help='Resume from last checkpoint')
    parser.add_argument('--model', type=str, default='m', choices=['n', 's', 'm', 'l'],
                        help='Model size: n(nano), s(small), m(medium), l(large)')
    args = parser.parse_args()

    train_model(resume=args.resume, model_size=args.model)
