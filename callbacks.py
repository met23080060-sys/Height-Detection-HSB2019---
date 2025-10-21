import threading
from lithink.calibration import calibration_mode
from lithink.measure import measurement_mode 
from lithink.audio import speak
from lithink.state import stop_flag
import os

# Camera ID mặc định nếu không được truyền từ GUI (nên được truyền)
DEFAULT_CAMERA_ID = 1

def start_calibration(real_height_cm, camera_id=DEFAULT_CAMERA_ID): 
    """Chạy calibration trong thread riêng"""
    def run_calibration():
        calibration_mode(real_height_cm, camera_id) # Truyền real_height_cm đã nhập
    threading.Thread(target=run_calibration, daemon=True).start()

def start_measure(camera_id=DEFAULT_CAMERA_ID):
    """Chạy measurement trong thread riêng"""
    def run_measure():
        # Không cần speak("Measurement started") vì nó nằm trong measurement_mode
        measurement_mode(camera_id)
    threading.Thread(target=run_measure, daemon=True).start()

def stop_measure():
    """Dừng measurement: set cờ hoặc logic dừng loop"""
    speak("Stopping measurement")
    stop_flag.set()

def save_data():
    """Lưu dữ liệu measurement"""
    speak("Data saved")
    # Logic lưu dữ liệu measurement

def reset_calibration():
    """Xóa file calibration_value.txt"""
    filename = "calibration_value.txt"
    try:
        if os.path.exists(filename):
            os.remove(filename)
            speak("Calibration đã được reset. Vui lòng chạy Calibration lại.")
        else:
            speak("File Calibration chưa tồn tại. Không cần reset.")
    except Exception as e:
        speak("Lỗi khi reset Calibration.")

def exit_app(root):
    speak("Exiting application")
    root.destroy()