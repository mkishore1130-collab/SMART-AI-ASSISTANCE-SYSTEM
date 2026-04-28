from ultralytics import YOLO
import cv2

model = YOLO("yolov8s.pt")  # 🔥 better accuracy

VEHICLE_CLASSES = [2, 3, 5, 7]

def analyze_traffic(frame):

    results = model(frame, conf=0.5)

    count = 0

    for r in results:
        for box in r.boxes:

            cls = int(box.cls[0])

            if cls in VEHICLE_CLASSES:
                count += 1

                x1, y1, x2, y2 = map(int, box.xyxy[0])
                label = r.names[cls]

                cv2.rectangle(frame, (x1,y1), (x2,y2), (0,255,0), 2)
                cv2.putText(frame, label, (x1,y1-10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,255,0), 2)

    if count < 4:
        level = "LOW 🟢"
        advice = "Smooth road"
    elif count < 10:
        level = "MEDIUM 🟡"
        advice = "Drive carefully"
    else:
        level = "HIGH 🔴"
        advice = "Heavy traffic"

    return frame, count, level, advice