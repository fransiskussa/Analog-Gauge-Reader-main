import cv2
import numpy as np
import matplotlib.pyplot as plt

# Path ke file gambar
image_path = "gauge/gauge-2.jpg"

# Load gambar
img = cv2.imread(image_path)
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# Threshold untuk menyorot bagian terang (layar)
_, thresh = cv2.threshold(gray, 180, 255, cv2.THRESH_BINARY)

# Cari kontur dari area terang
contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

# Filter kontur berdasarkan ukuran (abaikan yang terlalu kecil)
candidate_contours = [c for c in contours if cv2.contourArea(c) > 100]

# Cari kontur dengan rasio aspek mendekati bentuk layar (persegi panjang horizontal)
display_contour = max(candidate_contours, key=cv2.contourArea)
x, y, w, h = cv2.boundingRect(display_contour)

# Gambar bounding box untuk display
img_with_box = img.copy()
cv2.rectangle(img_with_box, (x, y), (x+w, y+h), (0, 255, 0), 2)

# Tampilkan bounding box
plt.imshow(cv2.cvtColor(img_with_box, cv2.COLOR_BGR2RGB))
# plt.axis("off")
# plt.title("Deteksi Display Angka")
# plt.show()

# Crop hanya bagian display angka
cropped_display = img[y:y+h, x:x+w]

# Simpan hasil crop
output_path = "cropped_display_only.jpg"
cv2.imwrite(output_path, cropped_display)
print(f"Hasil crop display disimpan di: {output_path}")

# Tampilkan hasil crop
# plt.imshow(cv2.cvtColor(cropped_display, cv2.COLOR_BGR2RGB))
# plt.axis("off")
# plt.title("Hasil Crop Display")
# plt.show()
