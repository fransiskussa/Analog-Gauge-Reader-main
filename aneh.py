import cv2
import matplotlib.pyplot as plt
import numpy as np

# Path ke gambar
image_path = "cropped_display.jpg"

# Load gambar
img = cv2.imread(image_path)
output = img.copy()

# Pusat dan radius lingkaran
center = (img.shape[1] // 2, img.shape[0] // 2)
radius = 50

# Buat layer kosong untuk outline 3D
outline_3d = np.zeros_like(img)

# --- Step 1: Gambar bayangan (dengan ketebalan lebih besar) ---
shadow_offset = (2, 2)  # offset ke kanan bawah
shadow_color = (0, 0, 0)  # hitam pekat
shadow_thickness = 6  # << Ditebalkan dari sebelumnya
cv2.circle(outline_3d, (center[0] + shadow_offset[0], center[1] + shadow_offset[1]), radius, shadow_color, shadow_thickness)

# --- Step 2: Gambar highlight (outline utama) ---
highlight_color = (255, 255, 255)  # putih
highlight_thickness = 2
cv2.circle(outline_3d, center, radius, highlight_color, highlight_thickness)

# --- Step 3: Gabungkan outline 3D ke gambar asli ---
combined = cv2.addWeighted(output, 1.0, outline_3d, 1.0, 0)

# Tampilkan hasil
plt.imshow(cv2.cvtColor(combined, cv2.COLOR_BGR2RGB))
plt.axis("off")
plt.title("Gauge dengan Outline 3D (Bayangan Tebal)")
plt.show()

# Simpan hasil dengan resize
resized = cv2.resize(combined, (153, 152))
cv2.imwrite("gauge_with_3d_outline.jpg", resized)
print("Hasil disimpan sebagai: gauge_with_3d_outline.jpg")
