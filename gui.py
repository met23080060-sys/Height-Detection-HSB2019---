import tkinter as tk

class HeightApp:
    # Cập nhật __init__ để nhận start_calibration_cb và start_measure_cb
    def __init__(self, start_calibration_cb, start_measure_cb, stop_cb, save_cb, exit_cb, reset_cb, bg="#2E4053", btn="#1ABC9C", fg="#FFFFFF"):
        self.root = tk.Tk()
        self.root.title("Height Measurement App")
        self.root.geometry("450x400") # Tăng kích thước cửa sổ
        self.root.configure(bg=bg)

        self.start_calibration_cb = start_calibration_cb
        self.start_measure_cb = start_measure_cb
        self.stop_cb = stop_cb
        self.save_cb = save_cb
        self.exit_cb = exit_cb
        self.reset_cb = reset_cb 

        # --- Ô Nhập liệu Chiều cao Thực tế (MỚI) ---
        tk.Label(self.root, text="Chiều cao thực tế (cm):", bg=bg, fg=fg).grid(row=0, column=0, padx=10, pady=5, sticky="w")
        
        self.real_height = tk.StringVar(value="163") # Giá trị mặc định
        self.height_entry = tk.Entry(self.root, textvariable=self.real_height, width=10)
        self.height_entry.grid(row=0, column=1, padx=10, pady=5, sticky="ew")
        # ---------------------------------------------

        # Nút Start Calibration
        self.calib_btn = tk.Button(self.root, text="1. Start Calibration", command=self.start_calibration_cb,
                                   bg="#3498DB", fg=fg, width=20, height=2)
        self.calib_btn.grid(row=1, column=0, padx=10, pady=5, sticky="ew")

        # Nút Start Measurement
        self.measure_btn = tk.Button(self.root, text="2. Start Measurement", command=self.start_measure_cb,
                                     bg="#2ECC71", fg=fg, width=20, height=2)
        self.measure_btn.grid(row=1, column=1, padx=10, pady=5, sticky="ew")

        # Nút Stop
        self.stop_btn = tk.Button(self.root, text="Stop", command=self.stop_cb,
                                  bg=btn, fg=fg, width=15, height=2)
        self.stop_btn.grid(row=2, column=0, padx=10, pady=5, sticky="ew")

        # Nút Save
        self.save_btn = tk.Button(self.root, text="Save", command=self.save_cb,
                                  bg=btn, fg=fg, width=15, height=2)
        self.save_btn.grid(row=2, column=1, padx=10, pady=5, sticky="ew")
        
        # Nút Reset Calibration
        self.reset_btn = tk.Button(self.root, text="Reset Calibration", command=self.reset_cb,
                                  bg="#E74C3C", fg=fg, width=15, height=2)
        self.reset_btn.grid(row=3, column=0, columnspan=2, padx=10, pady=5, sticky="ew")

        # Nút Exit
        self.exit_btn = tk.Button(self.root, text="Exit", command=self.exit_cb,
                                  bg="#34495E", fg=fg, width=15, height=2)
        self.exit_btn.grid(row=4, column=0, columnspan=2, padx=10, pady=5, sticky="ew")
        
        # Cấu hình grid để căn chỉnh
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=1)

    # Thêm hàm để lấy giá trị chiều cao thực
    def get_real_height(self):
        try:
            return float(self.real_height.get())
        except ValueError:
            return None

    def run(self):
        self.root.mainloop()