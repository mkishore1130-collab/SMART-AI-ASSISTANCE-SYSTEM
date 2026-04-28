import cv2
import mediapipe as mp
import time

mp_face_mesh = mp.solutions.face_mesh

# Create ONCE (important)
face_mesh = mp_face_mesh.FaceMesh(
    static_image_mode=False,
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

LEFT_EYE = [33, 160, 158, 133, 153, 144]
RIGHT_EYE = [362, 385, 387, 263, 373, 380]


def eye_aspect_ratio(landmarks, eye_points, w, h):
    points = [(int(landmarks[i].x * w), int(landmarks[i].y * h)) for i in eye_points]

    v1 = abs(points[1][1] - points[5][1])
    v2 = abs(points[2][1] - points[4][1])
    h_dist = abs(points[0][0] - points[3][0])

    return (v1 + v2) / (2.0 * h_dist)


def detect_drowsiness(frame, start_time):
    h, w, _ = frame.shape

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb)

    alert = False

    if results.multi_face_landmarks:
        for face_landmarks in results.multi_face_landmarks:

            left_ear = eye_aspect_ratio(face_landmarks.landmark, LEFT_EYE, w, h)
            right_ear = eye_aspect_ratio(face_landmarks.landmark, RIGHT_EYE, w, h)

            ear = (left_ear + right_ear) / 2

            if ear < 0.20:
                if start_time is None:
                    start_time = time.time()

                elif time.time() - start_time > 2:
                    alert = True
                    cv2.putText(frame, "DROWSY!", (50, 50),
                                cv2.FONT_HERSHEY_SIMPLEX, 1,
                                (0, 0, 255), 3)
            else:
                start_time = None

    return frame, alert, start_time