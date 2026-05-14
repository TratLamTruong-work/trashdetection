from ultralytics import YOLO
import cv2
import os
import argparse

CLASS_NAMES = {
    0: "Biodegradable",
    1: "Cardboard",
    2: "Glass",
    3: "Metal",
    4: "Paper",
    5: "Plastic"
}

def detect_image(model_path, image_path, output_path=None, conf_threshold=0.5):
    model = YOLO(model_path)

    results = model(image_path, conf=conf_threshold)

    detections = []
    for result in results:
        boxes = result.boxes
        for box in boxes:
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            x1, y1, x2, y2 = box.xyxy[0].tolist()

            detections.append({
                'class_id': cls_id,
                'class_name': CLASS_NAMES.get(cls_id, 'Unknown'),
                'confidence': conf,
                'bbox': [x1, y1, x2, y2]
            })

    if output_path:
        annotated = results[0].plot()
        cv2.imwrite(output_path, annotated)
        print(f"Saved annotated image to: {output_path}")

    return detections

def detect_video(model_path, video_path, output_path=None, conf_threshold=0.5):
    model = YOLO(model_path)

    cap = cv2.VideoCapture(video_path)

    if output_path:
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        results = model(frame, conf=conf_threshold)
        annotated_frame = results[0].plot()

        if output_path:
            out.write(annotated_frame)

        cv2.imshow('Trash Detection', annotated_frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    if output_path:
        out.release()
    cv2.destroyAllWindows()

def detect_webcam(model_path, conf_threshold=0.5):
    model = YOLO(model_path)

    cap = cv2.VideoCapture(0)

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        results = model(frame, conf=conf_threshold)
        annotated_frame = results[0].plot()

        cv2.imshow('Trash Detection - Webcam', annotated_frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='YOLOv11 Trash Detection')
    parser.add_argument('--model', type=str, required=True, help='Path to trained model')
    parser.add_argument('--source', type=str, required=True, help='Image, video path, or "webcam"')
    parser.add_argument('--output', type=str, default=None, help='Output path')
    parser.add_argument('--conf', type=float, default=0.5, help='Confidence threshold')

    args = parser.parse_args()

    if args.source == 'webcam':
        detect_webcam(args.model, args.conf)
    elif args.source.lower().endswith(('.mp4', '.avi', '.mov')):
        detect_video(args.model, args.source, args.output, args.conf)
    else:
        detections = detect_image(args.model, args.source, args.output, args.conf)
        print("\nDetections:")
        for det in detections:
            print(f"- {det['class_name']}: {det['confidence']:.2f}")
