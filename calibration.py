import cv2
import mediapipe as mp
from lithink.audio import speak

def calibration_mode(real_height_cm, camera_id=1): # Thêm tham số camera_id
    mp_pose = mp.solutions.pose
    pose = mp_pose.Pose(static_image_mode=False, min_detection_confidence=0.5, min_tracking_confidence=0.5)

    # Sửa đổi: Sử dụng camera_id được truyền vào
    cap = cv2.VideoCapture(camera_id)
    
    speak("Bắt đầu Calibration. Hãy đứng thẳng trước camera.")
    
    if not cap.isOpened():
        print(f"Lỗi: Cannot open camera with ID: {camera_id}")
        speak(f"Lỗi: Không thể mở camera ID {camera_id}.")
        return

    cm_per_pixel = None

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(rgb)

        if results.pose_landmarks:
            landmarks = results.pose_landmarks.landmark
            head_y = int(landmarks[mp_pose.PoseLandmark.NOSE].y * h)
            heel_y = int(landmarks[mp_pose.PoseLandmark.LEFT_HEEL].y * h)
            pixel_height = abs(heel_y - head_y)

            cv2.line(frame, (50, head_y), (50, heel_y), (0, 255, 0), 2)
            cv2.putText(frame, f"Pixel height: {pixel_height}", (50, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
            cv2.putText(frame, f"Real Height: {real_height_cm} cm", (50, 100),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            cv2.putText(frame, "Press 's' to save calibration", (50, h - 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

        cv2.imshow("Calibration", frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord('s') and results.pose_landmarks:
            if pixel_height > 0:
                cm_per_pixel = real_height_cm / pixel_height
                # Lưu file calibration_value.txt vào thư mục làm việc hiện tại
                with open("calibration_value.txt", "w") as f:
                    f.write(str(cm_per_pixel))
                speak("Calibration đã được lưu thành công.")
                break
        elif key == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    speak("Calibration đã kết thúc.")