import cv2
import matplotlib.pyplot as plt

# Path ke file gambar
image_path = "Screenshot 2025-04-15 173928.jpg"

# Load gambar
img = cv2.imread(image_path)
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# Blur dan deteksi tepi
blurred = cv2.GaussianBlur(gray, (5, 5), 0)
edges = cv2.Canny(blurred, 30, 150)

# Temukan kontur
contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

# Deteksi kontur terbesar
largest_contour = max(contours, key=cv2.contourArea)
x, y, w, h = cv2.boundingRect(largest_contour)

# Gambar bounding box untuk visualisasi (opsional)
img_with_box = img.copy()
cv2.rectangle(img_with_box, (x, y), (x+w, y+h), (0, 255, 0), 2)

# Tampilkan bounding box
plt.imshow(cv2.cvtColor(img_with_box, cv2.COLOR_BGR2RGB))
plt.axis("off")
plt.title("Bounding Box")
plt.show()

# Crop objek dari gambar
cropped = img[y:y+h, x:x+w]

# Simpan hasil crop
output_path = "cropped_display.jpg"
darker = cv2.convertScaleAbs(cropped, alpha=1.0, beta=-30)
cv2.imwrite(output_path, darker)
print(f"Hasil crop disimpan di: {output_path}")

# Tampilkan hasil crop
plt.imshow(cv2.cvtColor(cropped, cv2.COLOR_BGR2RGB))
plt.axis("off")
plt.title("Hasil Crop")
plt.show()
