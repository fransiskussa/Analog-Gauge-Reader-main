from pathlib import Path
from yolov5 import YOLOv5
import pathlib
temp = pathlib.PosixPath
pathlib.PosixPath = pathlib.WindowsPath
# Ganti path model dengan Path yang kompatibel dengan Windows
model_path = Path('C:\camera gauge\Analog-Gauge-Reader-main\Analog-Gauge-Reader-main\digital_display.pt')  # Ganti dengan path model Anda
model = YOLOv5(model_path, device='cpu')  # Load model

# Path gambar yang ingin diuji
image_path = 'images.jpg'  # Ganti dengan path gambar yang ingin diuji

# Melakukan prediksi pada gambar
results = model.predict(image_path)

# Menampilkan hasil deteksi
print(results.pandas().xywh)
