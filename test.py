import cv2
import mediapipe as mp
import numpy as np
import math


class HeightMeasurement:
    def __init__(self, reference_height_cm=21.0):
        """
        Khởi tạo hệ thống đo chiều cao
        reference_height_cm: Chiều cao thực của vật mẫu (mặc định A4 = 21cm)
        """
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=2,  # Model chính xác nhất
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.mp_draw = mp.solutions.drawing_utils

        # Thông số calibration
        self.pixels_per_cm = None
        self.reference_height_cm = reference_height_cm
        self.calibrated = False

    def calibrate_with_reference(self, frame, reference_pixel_height):
        """
        Calibrate camera dựa trên vật mẫu
        reference_pixel_height: Chiều cao của vật mẫu tính bằng pixel
        """
        self.pixels_per_cm = reference_pixel_height / self.reference_height_cm
        self.calibrated = True
        print(f"✓ Calibrated: {self.pixels_per_cm:.2f} pixels/cm")

    def calculate_distance(self, point1, point2):
        """Tính khoảng cách Euclidean giữa 2 điểm"""
        return math.sqrt((point2[0] - point1[0]) ** 2 + (point2[1] - point1[1]) ** 2)

    def measure_height(self, frame):
        """
        Đo chiều cao người trong frame
        Returns: (frame_with_annotations, height_cm)
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.pose.process(rgb_frame)

        height_cm = None

        if results.pose_landmarks:
            landmarks = results.pose_landmarks.landmark
            h, w, _ = frame.shape

            # Vẽ skeleton lên frame
            self.mp_draw.draw_landmarks(
                frame,
                results.pose_landmarks,
                self.mp_pose.POSE_CONNECTIONS,
                self.mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                self.mp_draw.DrawingSpec(color=(0, 0, 255), thickness=2)
            )

            # Lấy tọa độ các điểm quan trọng
            # Đầu: nose (0) hoặc trung bình của mắt/tai
            nose = landmarks[self.mp_pose.PoseLandmark.NOSE]
            left_eye = landmarks[self.mp_pose.PoseLandmark.LEFT_EYE]
            right_eye = landmarks[self.mp_pose.PoseLandmark.RIGHT_EYE]

            # Chân: trung bình của ankle và heel
            left_ankle = landmarks[self.mp_pose.PoseLandmark.LEFT_ANKLE]
            right_ankle = landmarks[self.mp_pose.PoseLandmark.RIGHT_ANKLE]
            left_heel = landmarks[self.mp_pose.PoseLandmark.LEFT_HEEL]
            right_heel = landmarks[self.mp_pose.PoseLandmark.RIGHT_HEEL]

            # Tính điểm đầu (trung bình mắt)
            head_x = (left_eye.x + right_eye.x) / 2 * w
            head_y = (left_eye.y + right_eye.y) / 2 * h

            # Tính điểm chân (trung bình ankle và heel)
            foot_x = (left_ankle.x + right_ankle.x + left_heel.x + right_heel.x) / 4 * w
            foot_y = (left_ankle.y + right_ankle.y + left_heel.y + right_heel.y) / 4 * h

            # Vẽ line đo chiều cao
            cv2.line(frame, (int(head_x), int(head_y)),
                     (int(foot_x), int(foot_y)), (255, 0, 0), 2)

            # Tính chiều cao bằng pixel
            height_pixels = self.calculate_distance(
                (head_x, head_y),
                (foot_x, foot_y)
            )

            # Chuyển đổi sang cm nếu đã calibrate
            if self.calibrated and self.pixels_per_cm:
                height_cm = height_pixels / self.pixels_per_cm

                # Hiển thị chiều cao
                cv2.putText(frame, f"Height: {height_cm:.1f} cm",
                            (50, 50), cv2.FONT_HERSHEY_SIMPLEX,
                            1.2, (0, 255, 0), 3)
            else:
                cv2.putText(frame, f"Height: {height_pixels:.0f} pixels (Not calibrated)",
                            (50, 50), cv2.FONT_HERSHEY_SIMPLEX,
                            0.8, (0, 0, 255), 2)

        return frame, height_cm

    def run_webcam(self, camera_index=0):
        """
        Chạy hệ thống với webcam
        camera_index: 0 cho webcam laptop, 1,2,... cho camera ngoài hoặc điện thoại
        """
        cap = cv2.VideoCapture(camera_index)

        if not cap.isOpened():
            print("❌ Không thể mở camera!")
            return

        print("📹 Camera đã sẵn sàng!")
        print("\n🎯 HƯỚNG DẪN:")
        print("- Nhấn 'C' để calibrate với vật mẫu (đặt vật mẫu thẳng đứng)")
        print("- Nhấn 'Q' để thoát")
        print("- Đứng thẳng, toàn thân vào khung hình để đo chính xác\n")

        calibration_mode = False
        ref_points = []

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            # Calibration mode
            if calibration_mode:
                frame_copy = frame.copy()
                cv2.putText(frame_copy, "CALIBRATION: Click 2 diem tren vat mau (top -> bottom)",
                            (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

                # Vẽ các điểm đã click
                for i, pt in enumerate(ref_points):
                    cv2.circle(frame_copy, pt, 5, (0, 255, 0), -1)
                    cv2.putText(frame_copy, f"P{i + 1}", (pt[0] + 10, pt[1]),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

                if len(ref_points) == 2:
                    cv2.line(frame_copy, ref_points[0], ref_points[1], (0, 255, 0), 2)
                    ref_height_pixels = self.calculate_distance(ref_points[0], ref_points[1])
                    cv2.putText(frame_copy, f"{ref_height_pixels:.0f} pixels",
                                (ref_points[1][0] + 10, ref_points[1][1]),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

                cv2.imshow('Height Measurement', frame_copy)
            else:
                # Normal measurement mode
                frame, height = self.measure_height(frame)

                # Hiển thị trạng thái
                status = "✓ Calibrated" if self.calibrated else "⚠ Not Calibrated (Press C)"
                color = (0, 255, 0) if self.calibrated else (0, 165, 255)
                cv2.putText(frame, status, (50, 100),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

                cv2.imshow('Height Measurement', frame)

            # Xử lý phím
            key = cv2.waitKey(1) & 0xFF

            if key == ord('q'):
                break
            elif key == ord('c') and not calibration_mode:
                print("\n📏 Bắt đầu calibration...")
                print(f"Đặt vật mẫu cao {self.reference_height_cm}cm vào khung hình")
                print("Click chuột vào 2 điểm đầu và cuối của vật mẫu")
                calibration_mode = True
                ref_points = []

                def mouse_callback(event, x, y, flags, param):
                    if event == cv2.EVENT_LBUTTONDOWN and len(ref_points) < 2:
                        ref_points.append((x, y))
                        print(f"✓ Điểm {len(ref_points)}: ({x}, {y})")

                        if len(ref_points) == 2:
                            ref_height_pixels = self.calculate_distance(ref_points[0], ref_points[1])
                            self.calibrate_with_reference(frame, ref_height_pixels)

                cv2.setMouseCallback('Height Measurement', mouse_callback)

            elif key == ord('c') and calibration_mode:
                if len(ref_points) == 2:
                    calibration_mode = False
                    cv2.setMouseCallback('Height Measurement', lambda *args: None)
                    print("✓ Calibration hoàn tất!\n")

        cap.release()
        cv2.destroyAllWindows()


# Sử dụng
if __name__ == "__main__":
    # Khởi tạo với vật mẫu A4 (21cm)
    # Bạn có thể thay đổi reference_height_cm theo vật mẫu của bạn
    system = HeightMeasurement(reference_height_cm=21.0)

    # Chạy với webcam (0 = webcam laptop, 1,2,... = camera ngoài)
    system.run_webcam(camera_index=0)

    # Để kết nối với điện thoại:
    # 1. Cài app "DroidCam" hoặc "IP Webcam" trên điện thoại
    # 2. Lấy URL stream (ví dụ: http://192.168.1.100:8080/video)
    # 3. Thay đổi: system.run_webcam("http://192.168.1.100:8080/video")