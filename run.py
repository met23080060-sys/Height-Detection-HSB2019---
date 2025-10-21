from lithink.gui import HeightApp
from lithink import callbacks
from lithink.audio import speak
from lithink.camera import get_available_cameras
import tkinter as tk

# Kế thừa HeightApp và thêm Camera Selector
class CameraSelectorApp(HeightApp):
    # Cập nhật __init__ để khớp với gui.py mới
    def __init__(self, start_calibration_cb, start_measure_cb, stop_cb, save_cb, exit_cb, reset_cb, bg="#2E4053", btn="#1ABC9C", fg="#FFFFFF"):
        
        # Gọi constructor cha
        super().__init__(start_calibration_cb, start_measure_cb, stop_cb, save_cb, exit_cb, reset_cb, bg, btn, fg)
        
        self.available_cameras = get_available_cameras()
        self.selected_camera_id = tk.StringVar(self.root)

        # Logic chọn camera (Vẫn ở hàng cuối cùng của GUI)
        if not self.available_cameras:
            self.selected_camera_id.set("No Camera Found")
            camera_options = ["No Camera Found"]
            self.measure_btn.config(state=tk.DISABLED)
            self.calib_btn.config(state=tk.DISABLED)
        else:
            default_id = self.available_cameras[0]
            self.selected_camera_id.set(str(default_id))
            camera_options = [str(i) for i in self.available_cameras]
        
        # Thêm nhãn và menu thả xuống cho Camera
        tk.Label(self.root, text="Select Camera ID:", bg=bg, fg=fg).grid(row=5, column=0, padx=10, pady=5, sticky="w") # Chuyển xuống row 5
        
        self.camera_menu = tk.OptionMenu(self.root, self.selected_camera_id, *camera_options)
        self.camera_menu.config(bg=btn, fg=fg, width=17) 
        self.camera_menu.grid(row=5, column=1, padx=10, pady=5, sticky="ew") # Chuyển xuống row 5

    def get_selected_camera_id(self):
        try:
            return int(self.selected_camera_id.get())
        except ValueError:
            return None
    
    # Hàm mới để lấy chiều cao thực từ Entry (Đã có trong HeightApp, nhưng để rõ ràng hơn thì nên có ở đây)
    # def get_real_height(self):
    #     try:
    #         return float(self.real_height.get())
    #     except ValueError:
    #         return None

def main():
    
    # Định nghĩa các hàm callback riêng
    def start_calibration_action():
        camera_id = app.get_selected_camera_id()
        real_height_cm = app.get_real_height() # Lấy giá trị từ Entry MỚI
        
        if camera_id is None:
            speak("Lỗi: Vui lòng chọn Camera.")
            return
        
        if real_height_cm is None or real_height_cm <= 0:
            speak("Lỗi: Chiều cao thực tế không hợp lệ.")
            return
            
        callbacks.start_calibration(real_height_cm=real_height_cm, camera_id=camera_id)

    def start_measure_action():
        camera_id = app.get_selected_camera_id()
        if camera_id is not None:
            callbacks.start_measure(camera_id=camera_id)
        else:
            speak("Cannot start measurement without a valid camera.")
            
    app = CameraSelectorApp(
        start_calibration_cb=start_calibration_action, 
        start_measure_cb=start_measure_action,       
        stop_cb=callbacks.stop_measure,
        save_cb=callbacks.save_data,
        exit_cb=lambda: callbacks.exit_app(app.root),
        reset_cb=callbacks.reset_calibration
    )
    
    app.run()

if __name__ == "__main__":
    main()