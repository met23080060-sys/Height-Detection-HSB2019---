import cv2
import mediapipe as mp
from lithink.audio import speak
from lithink.state import stop_flag
import os

def measurement_mode(camera_id=1):
    mp_pose = mp.solutions.pose
    pose = mp_pose.Pose(static_image_mode=False, min_detection_confidence=0.5, min_tracking_confidence=0.5)

    base_dir = os.path.dirname(__file__)
    # Điều chỉnh đường dẫn để tìm file calibration_value.txt ở thư mục gốc của dự án
    # Thay vì chỉ dùng os.path.join(base_dir, "calibration_value.txt")
    # Giả sử file calibration_value.txt được tạo trong thư mục gốc của dự án
    calibration_file_path = os.path.join(os.path.dirname(base_dir), "calibration_value.txt")
    
    if not os.path.exists(calibration_file_path):
        # Fallback: nếu không tìm thấy ở thư mục gốc, thử tìm trong cùng thư mục
        calibration_file_path = os.path.join(base_dir, "calibration_value.txt")
        if not os.path.exists(calibration_file_path):
            speak("Lỗi: Không tìm thấy file calibration_value.txt. Vui lòng thực hiện Calibration trước.")
            print("Error: calibration_value.txt not found.")
            return

    try:
        with open(calibration_file_path, "r") as f:
            cm_per_pixel = float(f.read().strip())
    except Exception as e:
        speak("Lỗi: Không thể đọc giá trị Calibration. Vui lòng kiểm tra file.")
        print(f"Error reading calibration file: {e}")
        return

    # Sửa đổi: Sử dụng camera_id được truyền vào
    cap = cv2.VideoCapture(camera_id)
    if not cap.isOpened():
        speak(f"Lỗi: Không thể mở camera ID {camera_id}.")
        print(f"Error: Cannot open camera with ID {camera_id}")
        return

    speak("Đo chiều cao đã bắt đầu. Vui lòng đứng thẳng.")

    while True:
        if stop_flag.is_set():
            break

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
            height_cm = pixel_height * cm_per_pixel

            cv2.line(frame, (50, head_y), (50, heel_y), (0, 255, 0), 2)
            cv2.putText(frame, f"Height: {height_cm:.1f} cm", (50, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

        cv2.imshow("Height Measurement", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    speak("Đo lường đã kết thúc.")