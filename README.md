# 🦜 Kicau Mania Interactive Hand Tracking

![Python](https://img.shields.io/badge/Python-3.14+-blue.svg)
![OpenCV](https://img.shields.io/badge/OpenCV-4.x-green.svg)
![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10.x-orange.svg)

**Kicau Mania Interactive Hand Tracking** adalah sebuah aplikasi Computer Vision interaktif dan menyenangkan yang mendeteksi gerakan tangan pengguna secara *real-time* melalui webcam. Program ini dirancang khusus untuk mengikuti tren "Kicau Mania", di mana saat pengguna menggerakkan tangan (bergoyang), program akan memicu berbagai efek multimedia interaktif.

---

## ✨ Fitur Utama

- ✋ **Real-Time Hand Tracking:** Menggunakan **MediaPipe Tasks Vision API** terbaru untuk mendeteksi kerangka (landmarks) pada maksimal 2 tangan secara simultan dengan tingkat akurasi dan performa yang tinggi.
- 🎵 **Continuous Background Audio:** Memanfaatkan library `pygame-ce` untuk memutar audio *backsound* (MP3) secara berulang (*looping*) di latar belakang sejak aplikasi dijalankan tanpa mengganggu performa utama.
- 🎥 **Dynamic Multimedia Triggers:** Sistem mendeteksi ketika pengguna sedang aktif bergerak (berdasarkan perubahan koordinat pergelangan tangan). Saat terdeteksi gerakan:
  - Membuka jendela pop-up video terpisah.
  - Memunculkan tulisan interaktif *"ASEK! GOYANG TERUS!!"* di layar utama.
- 🪄 **Intelligent Chroma Key & Auto-Cropping:** Memproses video *meme* (green screen) secara cerdas. Program akan memisahkan *background* warna hijau dan *letterbox* (garis hitam atas/bawah), lalu meng-*crop* fokus pada objek utama secara dinamis menggunakan kalkulasi *Bounding Box*. Objek tersebut lalu direplikasi ke empat sudut layar kamera pengguna.
- 🤖 **Auto-Download Model AI:** Program secara mandiri akan mengunduh file model `hand_landmarker.task` dari server Google saat pertama kali dijalankan.

---

## 📂 Struktur Direktori

Pastikan struktur direktori (terutama folder `assets`) sudah sesuai sebelum menjalankan program:

```text
KicauMania/
├── assets/
│   ├── backsound_kicau.mp3      # Audio utama yang terus diputar
│   ├── video_kicau.mp4          # Video yang muncul di pop-up baru
│   └── video_no_bg.mp4          # Video green-screen yang di-overlay ke kamera
├── models/
│   └── hand_landmarker.task     # (Otomatis didownload oleh script)
├── main.py                      # Script utama
└── README.md
```

---

## 🛠️ Instalasi & Kebutuhan Sistem

Program ini berjalan sangat baik di versi Python terbaru (termasuk Python 3.14). Berikut adalah library yang diperlukan:

1. **Install Dependencies:**
   Buka terminal atau Command Prompt dan jalankan perintah berikut:
   ```bash
   pip install opencv-python mediapipe pygame-ce numpy
   ```
   > **Catatan:** Kita menggunakan `pygame-ce` (Community Edition) karena memberikan dukungan yang jauh lebih baik dan kompatibel dengan arsitektur Python terbaru.

---

## 🚀 Cara Menjalankan Aplikasi

1. Buka terminal di dalam folder proyek `KicauMania`.
2. Jalankan script utama:
   ```bash
   python main.py
   ```
3. Izinkan akses webcam jika diminta oleh sistem operasi.
4. **Action!** Goyangkan tangan Anda ke kiri dan kanan di depan kamera untuk melihat efek video Kicau Mania bermunculan!
5. Untuk keluar dari aplikasi, tekan tombol **`ESC`** pada keyboard saat berada di jendela kamera.

---

## 🧠 Cara Kerja Logika Deteksi Gerakan (Motion Logic)

Program membandingkan titik kordinat sumbu X pada pergelangan tangan (*wrist*, landmark index ke-0) di setiap *frame*. Jika selisih dari koordinat *frame* sebelumnya lebih dari batas ambang (`MOVEMENT_THRESHOLD`), status akan berubah menjadi `is_moving`. Jika status ini bertahan stabil, seluruh efek visual akan dieksekusi ke layar. 

Apabila gerakan berhenti (ambang batas frame diam telah tercapai), program akan menutup jendela video pop-up dan menghilangkan objek dari layar kamera, kembali menunggu pengguna untuk bergerak lagi.

---

*Dibuat untuk seru-seruan dan simulasi pembelajaran Computer Vision tingkat lanjut menggunakan Python, OpenCV, dan MediaPipe.*
