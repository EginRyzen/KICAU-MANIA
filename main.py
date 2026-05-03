import cv2
import mediapipe as mp
import urllib.request
import os
import time
import pygame
import numpy as np

from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# 1. Download model jika belum ada
model_path = 'models/hand_landmarker.task'
if not os.path.exists(model_path):
    print("Mendownload model AI Hand Landmarker (ini hanya dilakukan sekali)...")
    urllib.request.urlretrieve(
        "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task",
        model_path
    )
    print("Download selesai!")

# 2. Setup konfigurasi Hand Landmarker
base_options = python.BaseOptions(model_asset_path=model_path)
options = vision.HandLandmarkerOptions(
    base_options=base_options,
    num_hands=2,
    running_mode=vision.RunningMode.VIDEO
)
detector = vision.HandLandmarker.create_from_options(options)

HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (0, 17), (17, 18), (18, 19), (19, 20)
]

# 3. Inisialisasi Audio dan Video
pygame.mixer.init()
try:
    pygame.mixer.music.load(os.path.join('assets', 'backsound_kicau.mp3'))
    pygame.mixer.music.play(-1) # -1 mengulang-ulang (looping)
    print("Audio Kicau Mania diputar!")
except Exception as e:
    print(f"Gagal memuat audio: {e}")

video_path = os.path.join('assets', 'video_kicau.mp4')
cap_video = cv2.VideoCapture(video_path)

video_nobg_path = os.path.join('assets', 'video_no_bg.mp4')
cap_video_nobg = cv2.VideoCapture(video_nobg_path)

cap = cv2.VideoCapture(0)
print("Kamera sedang dibuka... Tekan tombol 'ESC' pada keyboard untuk keluar.")

# Variabel deteksi gerakan
prev_wrists_x = []
frames_since_movement = 100
MOVEMENT_THRESHOLD = 0.015 # Seberapa sensitif gerakan tangannya
is_video_window_open = False

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break

    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
    timestamp_ms = int(time.time() * 1000)
    
    detection_result = detector.detect_for_video(mp_image, timestamp_ms)
    h, w, c = frame.shape

    # Deteksi Gerakan Tangan Kanan-Kiri
    if detection_result.hand_landmarks:
        current_wrists_x = [hand[0].x for hand in detection_result.hand_landmarks]
        
        if len(current_wrists_x) == len(prev_wrists_x):
            is_moving = False
            for curr_x, prev_x in zip(current_wrists_x, prev_wrists_x):
                if abs(curr_x - prev_x) > MOVEMENT_THRESHOLD:
                    is_moving = True
                    break
            
            if is_moving:
                frames_since_movement = 0
            else:
                frames_since_movement += 1
        else:
            frames_since_movement = 0
            
        prev_wrists_x = current_wrists_x
        
        # Gambarkan Titik & Garis Tangan
        for hand_landmarks in detection_result.hand_landmarks:
            for connection in HAND_CONNECTIONS:
                idx1, idx2 = connection
                lm1, lm2 = hand_landmarks[idx1], hand_landmarks[idx2]
                x1, y1 = int(lm1.x * w), int(lm1.y * h)
                x2, y2 = int(lm2.x * w), int(lm2.y * h)
                cv2.line(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

            for landmark in hand_landmarks:
                cv2.circle(frame, (int(landmark.x * w), int(landmark.y * h)), 4, (0, 0, 255), -1)
    else:
        frames_since_movement += 1
        prev_wrists_x = []

    # Jika tangan sedang bergerak (kurang dari 10 frame sejak gerakan terakhir)
    if frames_since_movement < 10:
        # 1. Video Pop Up (video_kicau.mp4)
        success_vid, frame_vid = cap_video.read()
        if not success_vid:
            cap_video.set(cv2.CAP_PROP_POS_FRAMES, 0)
            success_vid, frame_vid = cap_video.read()
            
        if success_vid:
            cv2.imshow('Video Kicau Mania', frame_vid)
            is_video_window_open = True
            
        # 2. Video Green Screen di Kamera (video_no_bg.mp4)
        success_nobg, frame_nobg = cap_video_nobg.read()
        if not success_nobg:
            cap_video_nobg.set(cv2.CAP_PROP_POS_FRAMES, 0)
            success_nobg, frame_nobg = cap_video_nobg.read()
            
        if success_nobg:
            cv2.putText(frame, "ASEK! GOYANG TERUS!!", (50, 50), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 3)
            
            # 1. Cari area kucing saja (Abaikan warna hijau dan garis hitam)
            hsv = cv2.cvtColor(frame_nobg, cv2.COLOR_BGR2HSV)
            
            # Deteksi hijau (background)
            lower_green = np.array([35, 40, 40])
            upper_green = np.array([85, 255, 255])
            mask_green = cv2.inRange(hsv, lower_green, upper_green)
            
            # Deteksi hitam (garis hitam letterboxing di atas/bawah)
            lower_black = np.array([0, 0, 0])
            upper_black = np.array([180, 255, 20])
            mask_black = cv2.inRange(hsv, lower_black, upper_black)
            
            # Gabungkan mask background (hijau dan hitam)
            mask_full = cv2.bitwise_or(mask_green, mask_black)
            mask_inv_full = cv2.bitwise_not(mask_full)
            
            # Cari posisi/koordinat kucing (bounding box) berdasarkan objek selain hijau & hitam
            coords = cv2.findNonZero(mask_inv_full)
            if coords is not None:
                x_cat, y_cat, w_cat, h_cat = cv2.boundingRect(coords)
                # Crop agar fokus ke objek kucingnya saja
                frame_nobg_cropped = frame_nobg[y_cat:y_cat+h_cat, x_cat:x_cat+w_cat]
                mask_inv_cropped = mask_inv_full[y_cat:y_cat+h_cat, x_cat:x_cat+w_cat]
            else:
                frame_nobg_cropped = frame_nobg
                mask_inv_cropped = mask_inv_full
                
            # 2. Resize video hasil crop menjadi pas di layar
            vid_size = 150
            small_vid = cv2.resize(frame_nobg_cropped, (vid_size, vid_size))
            mask_inv = cv2.resize(mask_inv_cropped, (vid_size, vid_size), interpolation=cv2.INTER_NEAREST)
            mask = cv2.bitwise_not(mask_inv)

            # Ekstrak objek video tanpa green screen
            fg = cv2.bitwise_and(small_vid, small_vid, mask=mask_inv)
            
            # Tentukan titik-titik lokasi di kamera
            positions = [
                (20, 80),                    # Kiri Atas
                (w - vid_size - 20, 80),     # Kanan Atas
                (20, h - vid_size - 20),     # Kiri Bawah
                (w - vid_size - 20, h - vid_size - 20) # Kanan Bawah
            ]
            
            for (x, y) in positions:
                if y + vid_size < h and x + vid_size < w:
                    roi = frame[y:y+vid_size, x:x+vid_size]
                    bg = cv2.bitwise_and(roi, roi, mask=mask)
                    dst = cv2.add(bg, fg)
                    frame[y:y+vid_size, x:x+vid_size] = dst
    else:
        # Jika berhenti, tutup pop up video pertama
        if is_video_window_open:
            try:
                cv2.destroyWindow('Video Kicau Mania')
            except cv2.error:
                pass
            is_video_window_open = False

    cv2.imshow('Deteksi Gerakan Tangan - Kicau Mania', frame)

    if cv2.waitKey(5) & 0xFF == 27:
        break

cap.release()
cap_video.release()
cap_video_nobg.release()
pygame.mixer.quit()
cv2.destroyAllWindows()
