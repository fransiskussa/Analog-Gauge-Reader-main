from ultralytics import YOLO
model = YOLO("roboflow.pt")  # Ganti path sesuai dengan lokasi best.pt kamu

results = model.predict(
    source="ocr.jpg",  # Ganti dengan path ke file gambar kamu
    conf=0.50,                    # Confidence threshold
    iou=0.50,
    save=True,                    # Menyimpan hasil ke folder runs/predict/
    show=True                     # Menampilkan hasil deteksi jika dijalankan lokal
)
