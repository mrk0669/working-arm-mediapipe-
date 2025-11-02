import cv2
import mediapipe as mp
import math
import serial
import time

# === Serial Setup ===
arduino = serial.Serial('COM3', 115200)  # change if needed
time.sleep(2)
print("✅ Connected to ESP32 (COM3)")

# === Mediapipe Setup ===
mp_pose = mp.solutions.pose
pose = mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)
prev_SA, prev_EA, prev_WA = 0, 0, 0
last_send_time = time.time()

def calc_angle(a, b, c):
    """Calculate angle between three points."""
    ang = math.degrees(math.atan2(c[1]-b[1], c[0]-b[0]) -
                       math.atan2(a[1]-b[1], a[0]-b[0]))
    ang = abs(ang)
    if ang > 180:
        ang = 360 - ang
    return int(ang)

while True:
    success, img = cap.read()
    if not success:
        break

    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = pose.process(img_rgb)

    if results.pose_landmarks:
        lm = results.pose_landmarks.landmark
        h, w, _ = img.shape

        # === Shoulder angle (24,12,14) ===
        a1, b1, c1 = (lm[24].x, lm[24].y), (lm[12].x, lm[12].y), (lm[14].x, lm[14].y)
        SA = calc_angle(a1, b1, c1)

        # === Elbow angle (12,14,16) ===
        a2, b2, c2 = (lm[12].x, lm[12].y), (lm[14].x, lm[14].y), (lm[16].x, lm[16].y)
        EA = calc_angle(a2, b2, c2)

        # === Wrist angle (11,13,15) ===
        a3, b3, c3 = (lm[11].x, lm[11].y), (lm[13].x, lm[13].y), (lm[15].x, lm[15].y)
        WA = calc_angle(a3, b3, c3)

        # === Show on frame ===
        cv2.putText(img, f'SA:{SA}', (int(b1[0]*w), int(b1[1]*h)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)
        cv2.putText(img, f'EA:{EA}', (int(b2[0]*w), int(b2[1]*h)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,0), 2)
        cv2.putText(img, f'WA:{WA}', (int(b3[0]*w), int(b3[1]*h)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,128,255), 2)

        # === Draw skeleton ===
        mp_draw.draw_landmarks(img, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

        # === Send data if any angle changed >=15° or every 0.3s ===
        current_time = time.time()
        if ((abs(SA - prev_SA) >= 15) or (abs(EA - prev_EA) >= 15) or (abs(WA - prev_WA) >= 15)) and \
            (current_time - last_send_time >= 0.3):
            
            prev_SA, prev_EA, prev_WA = SA, EA, WA
            last_send_time = current_time
            data = f"{SA},{EA},{WA}\n"
            arduino.write(data.encode())
            print(f"Sent → SA:{SA} | EA:{EA} | WA:{WA}")

    cv2.imshow("Arm Tracking (Press 'q' to Quit)", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
arduino.close()
cv2.destroyAllWindows()
print("✅ Closed all resources.")
