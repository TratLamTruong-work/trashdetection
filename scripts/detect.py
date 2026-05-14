
from ultralytics import YOLO
import cv2
import os
import time
import argparse
from collections import defaultdict

CLASS_NAMES = {
    0: "Biodegradable",
    1: "Cardboard",
    2: "Glass",
    3: "Metal",
    4: "Paper",
    5: "Plastic"
}

GROUP_NAMES = {
    "Biodegradable": "Organic",

    "Paper": "Recyclable",
    "Cardboard": "Recyclable",
    "Plastic": "Recyclable",
    "Glass": "Recyclable",
    "Metal": "Recyclable",
}

CLASS_COLORS = {
    0: (0, 165, 255),   # Orange - Biodegradable
    1: (0, 100, 200),   # Brown - Cardboard
    2: (255, 200, 0),   # Cyan - Glass
    3: (128, 128, 128), # Gray - Metal
    4: (255, 255, 255), # White - Paper
    5: (0, 0, 255),     # Red - Plastic
}

def get_group(class_name):
    return GROUP_NAMES.get(class_name, "Other")


def detect_image(model_path, image_path, output_path=None, conf_threshold=0.5):
    """Detect trash in a single image."""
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
    """Detect trash in video file."""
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


def detect_realtime(model_path, source=0, conf_threshold=0.5, save_dir=None):
    """
    Realtime trash detection with FPS counter and statistics.

    Args:
        model_path: Path to trained model weights
        source: Camera index (0, 1, ...) or RTSP URL string
        conf_threshold: Confidence threshold
        save_dir: Directory to save screenshots (optional)
    """
    model = YOLO(model_path)

    # Open camera/stream
    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        print(f"Error: Cannot open camera/stream: {source}")
        return

    # Get camera info
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    print(f"Camera opened: {width}x{height}")
    print("Controls: 'q' = quit, 's' = screenshot, '+'/'-' = adjust confidence")

    if save_dir:
        os.makedirs(save_dir, exist_ok=True)

    # FPS tracking
    fps_list = []
    frame_count = 0

    # Stats tracking
    total_detections = defaultdict(int)

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            print("Lost camera feed, retrying...")
            cap.release()
            time.sleep(1)
            cap = cv2.VideoCapture(source)
            continue

        # Measure inference time
        t_start = time.time()
        results = model(frame, conf=conf_threshold, verbose=False)
        t_inference = time.time() - t_start

        # Calculate FPS
        fps = 1.0 / t_inference if t_inference > 0 else 0
        fps_list.append(fps)
        if len(fps_list) > 30:
            fps_list.pop(0)
        avg_fps = sum(fps_list) / len(fps_list)

        # Get detections for this frame
        frame_detections = defaultdict(int)
        for result in results:
            for box in result.boxes:
                cls_id = int(box.cls[0])
                cls_name = CLASS_NAMES.get(cls_id, "Unknown")
                group_name = get_group(cls_name)

                frame_detections[group_name] += 1
                total_detections[group_name] += 1

        # Draw annotated frame
        annotated = frame.copy()

        for result in results:
            for box in result.boxes:
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])
                x1, y1, x2, y2 = map(int, box.xyxy[0])

                cls_name = CLASS_NAMES.get(cls_id, "Unknown")
                group_name = get_group(cls_name)

                label = f"{cls_name} ({group_name}) {conf:.2f}"

                # Draw box
                cv2.rectangle(annotated, (x1, y1), (x2, y2), (255, 0, 255), 2)

                # Draw label
                cv2.putText(annotated, label, (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        # Draw FPS counter (top-left)
        fps_text = f"FPS: {avg_fps:.1f}"
        cv2.rectangle(annotated, (5, 5), (180, 35), (0, 0, 0), -1)
        cv2.putText(annotated, fps_text, (10, 28),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        # Draw confidence threshold
        conf_text = f"Conf: {conf_threshold:.2f}"
        cv2.rectangle(annotated, (5, 40), (180, 70), (0, 0, 0), -1)
        cv2.putText(annotated, conf_text, (10, 63),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

        # Draw detection stats (top-right)
        if frame_detections:
            y_offset = 30
            max_text_width = 250
            cv2.rectangle(annotated, (width - max_text_width - 10, 5),
                          (width - 5, 5 + len(frame_detections) * 30 + 10),
                          (0, 0, 0), -1)
            for cls_name, count in sorted(frame_detections.items()):
                text = f"{cls_name}: {count}"
                cv2.putText(annotated, text,
                            (width - max_text_width, y_offset),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                y_offset += 30

        cv2.imshow('Trash Detection - Realtime', annotated)
        frame_count += 1

        # Key controls
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('s'):
            # Screenshot
            if save_dir:
                screenshot_path = os.path.join(save_dir, f"screenshot_{frame_count}.jpg")
            else:
                screenshot_path = f"screenshot_{frame_count}.jpg"
            cv2.imwrite(screenshot_path, annotated)
            print(f"Screenshot saved: {screenshot_path}")
        elif key == ord('+') or key == ord('='):
            conf_threshold = min(0.95, conf_threshold + 0.05)
            print(f"Confidence threshold: {conf_threshold:.2f}")
        elif key == ord('-'):
            conf_threshold = max(0.05, conf_threshold - 0.05)
            print(f"Confidence threshold: {conf_threshold:.2f}")

    cap.release()
    cv2.destroyAllWindows()

    # Print session summary
    print(f"\n{'='*40}")
    print(f"Session Summary ({frame_count} frames)")
    print(f"Average FPS: {avg_fps:.1f}")
    if total_detections:
        print("Total detections:")
        for cls_name, count in sorted(total_detections.items()):
            print(f"  {cls_name}: {count}")
    print(f"{'='*40}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='YOLOv8 Trash Detection')
    parser.add_argument('--model', type=str, required=True, help='Path to trained model')
    parser.add_argument('--source', type=str, required=True,
                        help='Image/video path, "webcam", "webcam:1", or RTSP URL')
    parser.add_argument('--output', type=str, default=None, help='Output path')
    parser.add_argument('--conf', type=float, default=0.5, help='Confidence threshold')
    parser.add_argument('--save-dir', type=str, default=None,
                        help='Directory for screenshots (realtime mode)')

    args = parser.parse_args()

    if args.source.startswith('webcam'):
        # Parse camera index: "webcam" -> 0, "webcam:1" -> 1
        if ':' in args.source:
            cam_idx = int(args.source.split(':')[1])
        else:
            cam_idx = 0
        detect_realtime(args.model, source=cam_idx, conf_threshold=args.conf,
                        save_dir=args.save_dir)
    elif args.source.startswith('rtsp://') or args.source.startswith('http'):
        # RTSP or HTTP stream
        detect_realtime(args.model, source=args.source, conf_threshold=args.conf,
                        save_dir=args.save_dir)
    elif args.source.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')):
        detect_video(args.model, args.source, args.output, args.conf)
    else:
        detections = detect_image(args.model, args.source, args.output, args.conf)
        print("\nDetections:")
        for det in detections:
            print(f"- {det['class_name']}: {det['confidence']:.2f} "
                  f"at [{det['bbox'][0]:.0f}, {det['bbox'][1]:.0f}, "
                  f"{det['bbox'][2]:.0f}, {det['bbox'][3]:.0f}]")
