import cv2
import numpy as np
import matplotlib.pyplot as plt

# Path ke gambar
image_path = "gauge/gauge-6.jpg"

# Load dan ubah ke grayscale
img = cv2.imread(image_path)
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# Preprocessing: blur dan edge detection
blurred = cv2.GaussianBlur(gray, (5, 5), 0)
edges = cv2.Canny(blurred, 50, 150)

# Deteksi garis dengan Hough Transform
lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=100, minLineLength=30, maxLineGap=5)

# Copy gambar untuk hasil
output = img.copy()

# Pusat gauge (diasumsikan di tengah)
center = (img.shape[1] // 2, img.shape[0] // 2)

# Gambar garis yang terdeteksi
if lines is not None:
    longest_line = None
    max_length = 0

    for line in lines:
        x1, y1, x2, y2 = line[0]
        length = np.sqrt((x2 - x1)**2 + (y2 - y1)**2)

        # Ambil garis terpanjang yang melewati dekat pusat (asumsi: itu jarumnya)
        if length > max_length and (min(x1, x2) < center[0] < max(x1, x2)) and (min(y1, y2) < center[1] < max(y1, y2)):
            max_length = length
            longest_line = (x1, y1, x2, y2)

    if longest_line:
        x1, y1, x2, y2 = longest_line
        cv2.line(output, (x1, y1), (x2, y2), (0, 0, 255), 3)  # garis merah
        cv2.circle(output, center, 5, (0, 255, 0), -1)  # titik pusat

        # Hitung sudut (opsional)
        angle = np.degrees(np.arctan2(center[1] - y2, x2 - center[0]))
        print(f"Sudut jarum: {angle:.2f}°")

# Tampilkan hasil
plt.imshow(cv2.cvtColor(output, cv2.COLOR_BGR2RGB))
plt.axis("off")
plt.title("Deteksi Jarum Gauge")
plt.show()

# Simpan hasil
cv2.imwrite("gauge_needle_detected.jpg", output)
