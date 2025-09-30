import cv2
import time

def take_photo():
    try:
        camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

        if not camera.isOpened():
            raise IOError("Cannot open webcam")

        # Set resolusi HD
        camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)

        # ✅ Tambahkan waktu tunggu agar auto-focus jalan
        time.sleep(5)

        # ✅ Ambil beberapa frame biar kamera stabil
        for i in range(10):
            ret, frame = camera.read()
            if not ret:
                raise IOError("Cannot read frame from webcam")

        # Simpan frame terakhir
        cv2.imwrite('photo.jpg', frame)
        print("High-resolution photo taken and saved as photo.jpg")

    except IOError as e:
        print(f"Error: {e}")

    finally:
        if 'camera' in locals() and camera.isOpened():
            camera.release()

if __name__ == '__main__':
    take_photo()
