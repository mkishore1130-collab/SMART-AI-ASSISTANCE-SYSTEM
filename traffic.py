from ultralytics import YOLO
import cv2

model = YOLO("yolov8s.pt")

def detect_potholes(frame):

    results = model(frame, conf=0.25)

    count = 0

    for r in results:
        for box in r.boxes:
            count += 1

            x1, y1, x2, y2 = map(int, box.xyxy[0])

            cv2.rectangle(frame, (x1,y1), (x2,y2), (0,0,255), 2)
            cv2.putText(frame, "Pothole", (x1,y1-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,0,255), 2)

    if count > 0:
        cv2.putText(frame, "Pothole Ahead!", (20,40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 3)

    return frame