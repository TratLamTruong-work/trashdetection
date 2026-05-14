from ultralytics import YOLO
import os

def train_model():
    model = YOLO('yolo11s.pt')

    data_yaml = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data.yaml')

    results = model.train(
        data=data_yaml,
        epochs=150,
        imgsz=640,
        batch=8,
        name='trash_detection_v4',
        patience=30,
        save=True,
        device='0',
        workers=2,
        optimizer='AdamW',
        lr0=0.002,
        lrf=0.01,
        momentum=0.937,
        weight_decay=0.0005,
        warmup_epochs=5,
        warmup_momentum=0.8,
        warmup_bias_lr=0.05,
        box=7.5,
        cls=1.0,
        dfl=1.5,
        mosaic=1.0,
        mixup=0.15,
        copy_paste=0.1,
        augment=True,
        hsv_h=0.015,
        hsv_s=0.7,
        hsv_v=0.4,
        degrees=10.0,
        translate=0.1,
        scale=0.5,
        shear=2.0,
        perspective=0.0,
        flipud=0.0,
        fliplr=0.5,
    )

    print("Training completed!")
    print(f"Best model saved at: {results.save_dir}/weights/best.pt")

if __name__ == '__main__':
    train_model()
