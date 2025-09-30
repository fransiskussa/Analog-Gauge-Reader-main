import cv2
import numpy as np
from imutils import contours
import imutils

# Lookup table segment untuk setiap angka
DIGITS_LOOKUP = {
    (1, 1, 1, 0, 1, 1, 1): 0,
    (0, 0, 1, 0, 0, 1, 0): 1,
    (1, 0, 1, 1, 1, 0, 1): 2,
    (1, 0, 1, 1, 0, 1, 1): 3,
    (0, 1, 1, 1, 0, 1, 0): 4,
    (1, 1, 0, 1, 0, 1, 1): 5,
    (1, 1, 0, 1, 1, 1, 1): 6,
    (1, 0, 1, 0, 0, 1, 0): 7,
    (1, 1, 1, 1, 1, 1, 1): 8,
    (1, 1, 1, 1, 0, 1, 1): 9
}

# Load image
image_path = "Scale_Reading_1.jpg"
image = cv2.imread(image_path)

if image is None:
    print("Gambar tidak ditemukan.")
    exit()

# Konversi ke grayscale dan threshold
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)[1]

# Optimasi morfologi untuk menghubungkan bagian digit yang terpisah dan menghilangkan noise kecil
kernel_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel_open, iterations=1)
kernel_close = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel_close, iterations=1)

# Rotasi agar digit lurus
thresh_rotated = imutils.rotate_bound(thresh.copy(), -6)
image_rotated = imutils.rotate_bound(image.copy(), -6)

# Temukan kontur
cnts = cv2.findContours(thresh_rotated.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
cnts = imutils.grab_contours(cnts)
digitCnts = []

# Filter kontur berdasarkan ukuran bounding box dan aspect ratio
for c in cnts:
    (x, y, w, h) = cv2.boundingRect(c)
    aspect_ratio = w / float(h)
    if 0.2 < aspect_ratio < 1.0 and h >= 40 and h <= 120 and w >= 10 and w <= 60:
        digitCnts.append(c)
        cv2.rectangle(image_rotated, (x, y), (x + w, y + h), (0, 255, 0), 2)

if not digitCnts:
    print("No digit contours found. Coba sesuaikan parameter filter kontur.")
    cv2.imshow("Processed", thresh_rotated)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
    exit()

# Urutkan kontur dari kiri ke kanan
digitCnts = contours.sort_contours(digitCnts, method="left-to-right")[0]

digits = []

# Loop untuk masing-masing digit
for c in digitCnts:
    (x, y, w, h) = cv2.boundingRect(c)
    roi = thresh_rotated[y:y + h, x:x + w]
    roi_resized = cv2.resize(roi, (50, 100)) # Normalisasi ukuran ROI untuk segmentasi yang konsisten
    roiH, roiW = roi_resized.shape

    # Definisikan segmen dengan ukuran relatif terhadap ROI yang dinormalisasi
    segment_ratios = [
        ((0, 0), (1.0, 0.15)),      # top
        ((0, 0), (0.25, 0.5)),     # top-left
        ((0.75, 0), (1.0, 0.5)),    # top-right
        ((0, 0.4), (1.0, 0.6)),    # center
        ((0, 0.5), (0.25, 1.0)),    # bottom-left
        ((0.75, 0.5), (1.0, 1.0)),   # bottom-right
        ((0, 0.85), (1.0, 1.0))     # bottom
    ]

    on = [0] * len(segment_ratios)
    for i, ((x_start_ratio, y_start_ratio), (x_end_ratio, y_end_ratio)) in enumerate(segment_ratios):
        xA = int(roiW * x_start_ratio)
        yA = int(roiH * y_start_ratio)
        xB = int(roiW * x_end_ratio)
        yB = int(roiH * y_end_ratio)
        segROI = roi_resized[yA:yB, xA:xB]
        total = cv2.countNonZero(segROI)
        area = (xB - xA) * (yB - yA)
        if area > 0 and (total / float(area)) > 0.4:
            on[i] = 1

    digit = DIGITS_LOOKUP.get(tuple(on), '?')
    digits.append(digit)

# Tampilkan hasil
print("Hasil Deteksi Angka:", digits)

# Tampilkan gambar untuk debugging
cv2.imshow("Segmented Digits", image_rotated)
cv2.imshow("Threshold", thresh_rotated)
cv2.waitKey(0)
cv2.destroyAllWindows()