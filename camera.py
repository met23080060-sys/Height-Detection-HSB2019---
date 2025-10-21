import cv2

def read_frame(cap):
    """Đọc 1 khung hình"""
    ret, frame = cap.read()
    if not ret:
        return None
    return frame

def release_camera(cap):
    """Giải phóng camera"""
    cap.release()
    cv2.destroyAllWindows()

def get_available_cameras(max_id=5):
    """Quét và trả về danh sách các ID camera có sẵn (0, 1, 2,...)"""
    available_cameras = []
    for i in range(max_id):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            available_cameras.append(i)
            cap.release()
        else:
            # Sau khi gặp một ID không mở được, thường là hết camera
            # (Không hoàn toàn đúng trên mọi hệ thống, nhưng đủ cho mục đích này)
            pass
            
    return available_cameras