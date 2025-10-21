import pyttsx3
import pygame

# --- Khởi tạo giọng nói ---
engine = pyttsx3.init()
engine.setProperty('rate', 150)

def speak(text):
    """Đọc văn bản bằng giọng nói"""
    engine.say(text)
    engine.runAndWait()

# --- Âm thanh nền ---
def play_sound(file_path):
    """Phát âm thanh khởi động hoặc báo hiệu"""
    pygame.mixer.init()
    pygame.mixer.music.load("sound.mp3")
    pygame.mixer.music.play()
