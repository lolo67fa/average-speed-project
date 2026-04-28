import cv2
import requests
from ultralytics import YOLO

SERVER_URL = "http://127.0.0.1:5000/process_car"

videoA_name = "traffic_videoA.mp4"
videoB_name = "traffic_videoB.mp4"

model = YOLO("yolov8n.pt")

PLATE_NUMBER = "3472 DJN"
DISTANCE_METERS = 50
SPEED_LIMIT = 80

POINT_A_TIME = "08:15:00"
POINT_B_TIME = "08:15:15"
ELAPSED_TIME = 15


def detect_vehicle(video_path):
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        print("❌ Cannot open:", video_path)
        return False

    while True:
        ret, frame = cap.read()

        if not ret:
            break

        results = model(frame, verbose=False)

        for result in results:
            for box in result.boxes:
                cls = int(box.cls[0])

                if cls in [2, 3, 5, 7]:
                    cap.release()
                    return True

    cap.release()
    return False


print("Checking Camera A...")
a_found = detect_vehicle(videoA_name)

print("Checking Camera B...")
b_found = detect_vehicle(videoB_name)

if a_found and b_found:
    speed_mps = DISTANCE_METERS / ELAPSED_TIME
    speed_kmh = round(speed_mps * 3.6, 2)

    status = "Violation" if speed_kmh > SPEED_LIMIT else "Normal"

    data = {
        "plate": PLATE_NUMBER,
        "point_a_time": POINT_A_TIME,
        "point_b_time": POINT_B_TIME,
        "elapsed_time": ELAPSED_TIME,
        "distance": DISTANCE_METERS,
        "speed": speed_kmh,
        "status": status
    }

    try:
        response = requests.post(SERVER_URL, json=data)
        print("✅ Sent:", response.text)

    except Exception as e:
        print("❌ Server Error:", e)

else:
    print("❌ Vehicle not detected")