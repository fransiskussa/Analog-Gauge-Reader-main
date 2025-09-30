import cv2
import numpy as np
import time
import os
import math
import cv2
import time
import pandas as pd
import datetime
import string
import tensorflow as tf
import argparse
import os.path  
import sys
import pytesseract
from PIL import Image
import matplotlib.pyplot as plt

alphabet = string.digits + string.ascii_lowercase + '.'
blank_index = len(alphabet)
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def capture_photos(interval=10, camera_index=0):
    print("⏳ Menunggu selama 10 detik sebelum memulai...")
    # time.sleep(10)  # Delay selama 10 detik sebelum memulai

    cap = cv2.VideoCapture(camera_index, cv2.CAP_DSHOW)  # Menggunakan DirectShow untuk mempercepat inisialisasi

    # Set autofocus (jika didukung oleh kamera)
    cap.set(cv2.CAP_PROP_AUTOFOCUS, 0)

    # Set resolusi ke yang lebih tinggi (misalnya, 1920x1080)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
    # cap.set(cv2.CAP_PROP_FPS, 30)  # Set FPS ke 60
    time.sleep(5)
    # Set fokus manual ke nilai tertentu (eksperimen untuk hasil terbaik)
    # cap.set(cv2.CAP_PROP_FOCUS, 0) # Nilai fokus manual (0 - tak terhingga)
    if not cap.isOpened():
        print("⚠️ Tidak dapat membuka kamera!")
        return

    print(f"📷 Memulai pengambilan foto setiap {interval} detik.")
    folder_path = "gauge"
    os.makedirs(folder_path, exist_ok=True)

    i = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            print("⚠️ Gagal membaca frame dari kamera!")
            break

        # Skip the first frame to avoid orange tint
        if i == 0:
            print("⚠️ Melewati frame pertama untuk menghindari warna orange.")
            i += 1
            time.sleep(1)
            continue

        filename = os.path.join(f"photo_{1}.jpg")
        cv2.imwrite(filename, frame)
        print(f"✅ Foto {i} disimpan sebagai {filename}")

        # Crop foto sebanyak 4 kali
        # Koordinat dan ukuran untuk setiap crop
        crop_params = [
            (771, 562, 100, 136),  # x, y, w, h untuk crop 2
            (866, 641, 225, 220),   # x, y, w, h untuk crop 1
            (1027, 601, 242, 226),   # x, y, w, h untuk crop 3
            (1113, 575, 112, 135),
            (1222, 582, 100, 127)    # x, y, w, h untuk crop 4
                
        ]

        for j, (x, y, w, h) in enumerate(crop_params):
            cropped_image = frame[y:y+h, x:x+w]
            crop_filename = os.path.join(folder_path, f"gauge-{j+1}.jpg")
            # if j ==0:
            #     darker = cv2.convertScaleAbs(cropped_image, alpha=1.0, beta=-30)
            #     cropped_image = darker
            # else:
            #     cropped_image = frame[y:y+h, x:x+w]
            # bright = cv2.convertScaleAbs(cropped_image, alpha=1.0, beta=10)
            # if j in [1,2]:
                # cropped_image = cv2.resize(cropped_image, (300, 200))  # Ubah ukuran menjadi 200x200 piksel
            # elif j in [2]:
            #     cropped_image = cv2.resize(cropped_image, (300, 200))  # Ubah ukuran menjadi 200x200 piksel
            cv2.imwrite(crop_filename, cropped_image)
            print(f"✅ Crop {j+1} disimpan sebagai {crop_filename}")

        # i += 1
        process_gauge_images(folder_path)
        time.sleep(interval)
    cap.release()

    print("✅ Selesai mengambil semua foto.")
    
    # Panggil fungsi untuk memproses gambar gauge setelah pengambilan foto selesai

def process_gauge_images(folder_path="gauge", file_type="jpg"):
    if not os.path.exists(folder_path):
        print(f"Error: Folder '{folder_path}' tidak ditemukan!")
        return
    # image_files = [f for f in os.listdir(folder_path) if "gauge-" in f.lower() and f.lower().endswith(f".{file_type}") and int(f.split('-')[1].split('.')[0]) <= 3]
    image_files = [f for f in os.listdir(folder_path) if "gauge-" in f.lower() and f.lower().endswith(f".{file_type}") and 1 <= int(f.split('-')[1].split('.')[0]) <= 5]
    # image_files = [f for f in os.listdir(folder_path) if "gauge-" in f.lower() and f.lower().endswith(f".{file_type}") and int(f.split('-')[1].split('.')[0]) <= 3]
    
    if not image_files:
        print(f"Tidak ada gambar gauge dengan ekstensi .{file_type} di folder '{folder_path}'")
        return

    now = datetime.datetime.now()
    date_string = now.strftime("%Y-%m-%d %H:%M:%S")
        
    excel_file = "gauge_readings.xlsx"
        
        # Baca file Excel yang sudah ada jika ada
    if os.path.exists(excel_file):
        existing_df = pd.read_excel(excel_file)
    else:
        existing_df = pd.DataFrame()

        # Buat dictionary untuk data baru
    new_data = {'Date': date_string}

    extracted_text_1 = ""
    extracted_text_2 = ""
    gauge_number_1_value = ""

    for image_file in image_files:
        image_path = os.path.join(folder_path, image_file)
        print(f"\n📷 Memproses gambar: {image_file}")
        index = image_files.index(image_file) 
        
        if index == 0:
            try: 
                # detection_gauge_digital_setengah(image_path)
                detection_gauge(image_path)
                # print("hehe")
            except:
                print("❌ Gagal mendeteksi gauge 1, lewati...")
                new_data[f'Gauge Number {index}'] = 'N/A'
                # continue
        if index == 1:
            try:
                detection_gauge_digital_setengah(image_path)
                add_circles(image_path)
                # print("hehe")
            except:
                print("❌ Gagal mendeteksi digital 2, lewati...")
                new_data[f'Gauge Number {index}'] = 'N/A'
                # continue
        if index == 2:
            try:
                detection_gauge_digital_setengah(image_path)
                add_circles(image_path)
                # print("hehe")
            except:
                print("❌ Gagal mendeteksi digital 3, lewati...")
                # continue
                new_data[f'Gauge Number {index}'] = 'N/A'
        if index > 2:
            try:
                detection_digital(image_path)
                # print("hehe")
            except:
                print("❌ Gagal mendeteksi digital, lewati...")
                # continue    

        img = cv2.imread(image_path)
        # Tambahkan indeks ke nama file untuk mempermudah identifikasi
        # print(f"Memproses gambar ke-{image_files.index(image_file) + 1} dari {len(image_files)}")
        if img is None:
            print(f"❌ Gagal membaca {image_file}, lewati...")
            continue

        gauge_number = int(image_file.split('-')[1].split('.')[0])
        # if image_file == "gauge-1.jpg":
        #     x, y, r = calibrate_gauge(gauge_number, file_type)

        #     data = {
        #     "min_angle": (50, 50),
        #     "max_angle": (305, 305),
        #     "min_value": (-1, -1),
        #     "max_value": (0, 0),
        #     "units": ("PSI", "psu")
        #     }

        #     min_angle = data["min_angle"][gauge_number-1]
        #     max_angle = data["max_angle"][gauge_number-1]
        #     min_value = data["min_value"][gauge_number-1]
        #     max_value = data["max_value"][gauge_number-1]
        #     units = data["units"][gauge_number-1]
        # else:
        #     x, y, r = 0, 0, 0
        #     min_angle, max_angle, min_value, max_value, units = 0, 0, 0, 0, ""

        
        
        if index < 3:
            
            try:
                # detection_gauge(image_path)
                x, y, r = calibrate_gauge(gauge_number, file_type)
                print("gauge number 7",gauge_number)
                data = {
                "min_angle": (20,20,20),
                "max_angle": (340,340,340),
                "min_value": (-40,-40,-40),
                "max_value": (40,40,40),
                "units": ("%", "%", "%")
                }

                min_angle = data["min_angle"][gauge_number-1]
                max_angle = data["max_angle"][gauge_number-1]
                min_value = data["min_value"][gauge_number-1]
                max_value = data["max_value"][gauge_number-1]
                units = data["units"][gauge_number-1]
                val = get_current_value(img, min_angle, max_angle, min_value, max_value, x, y, r, gauge_number, file_type)
                gauge_number_1_value = f"{float(int(val * 100) / 100)} {units}"
                new_data[f'Gauge Number {index}'] = gauge_number_1_value
            except:
                new_data[f'Gauge Number {index}'] = 'N/A'

        # if image_file == "gauge-2.jpg":
        #     extracted_text_1 = read_and_predict(image_path, 'model_float16.tflite')
        #     new_data['Digital Display 1'] = extracted_text_1
        # if image_file == "gauge-3.jpg":
        #     extracted_text_2 = read_and_predict(image_path, 'model_float16.tflite')
        #     new_data['Digital Display 2'] = extracted_text_2
        if index > 2:
            try:
                extracted = terserrat(image_path)
                print(extracted)
                print(image_path)
                new_data[f'Digital Display {index}'] = extracted

            except:
                new_data[f'Digital Display {index}'] = 'N/A'

        print("Data baru:", new_data)
        # Buat DataFrame dari data baru
    df = pd.DataFrame([new_data])

        # Gabungkan DataFrame yang sudah ada dengan DataFrame baru
    df = pd.concat([existing_df, df], ignore_index=True)

        # Simpan ke Excel
    df.to_excel(excel_file, index=False)


    
    

# def avg_circles(circles, b):
#     avg_x=0
#     avg_y=0
#     avg_r=0
#     for i in range(b):
#         #optional - average for multiple circles (can happen when a gauge is at a slight angle)
#         avg_x = avg_x + circles[0][i][0]
#         avg_y = avg_y + circles[0][i][1]
#         avg_r = avg_r + circles[0][i][2]
#     avg_x = int(avg_x/(b))
#     avg_y = int(avg_y/(b))
#     avg_r = int(avg_r/(b))
#     return avg_x, avg_y, avg_r

def avg_circles(circles, b):
    avg_x = 0
    avg_y = 0
    avg_r = 0
    print(f"Jumlah lingkaran: {b}")
    for i in range(b):
        x = circles[0][i][0]
        y = circles[0][i][1]
        r = circles[0][i][2]
        print(f"Circle {i}: x={x}, y={y}, r={r}")
        avg_x += x
        avg_y += y
        avg_r += r
    avg_x = int(avg_x / b)
    avg_y = int(avg_y / b)
    avg_r = int(avg_r / b)
    print(f"Rata-rata: x={avg_x}, y={avg_y}, r={avg_r}")
    return avg_x, avg_y, avg_r

def dist_2_pts(x1, y1, x2, y2):
    #print np.sqrt((x2-x1)^2+(y2-y1)^2)
    return np.sqrt((x2 - x1)**2 + (y2 - y1)**2)

def calibrate_gauge(gauge_number, file_type):
    '''
        This function should be run using a test image in order to calibrate the range available to the dial as well as the
        units.  It works by first finding the center point and radius of the gauge.  Then it draws lines at hard coded intervals
        (separation) in degrees.  It then prompts the user to enter position in degrees of the lowest possible value of the gauge,
        as well as the starting value (which is probably zero in most cases but it won't assume that).  It will then ask for the
        position in degrees of the largest possible value of the gauge. Finally, it will ask for the units.  This assumes that
        the gauge is linear (as most probably are).
        It will return the min value with angle in degrees (as a tuple), the max value with angle in degrees (as a tuple),
        and the units (as a string).
    '''

    img = cv2.imread('gauge/gauge-%s.%s' %(gauge_number, file_type))
    # import cv2

# img = cv2.imread('image.png')
    # resized = cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    height, width = img.shape[:2]
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)  #convert to gray
    #gray = cv2.GaussianBlur(gray, (5, 5), 0)
    # gray = cv2.medianBlur(gray, 5)

    #for testing, output gray image
    #cv2.imwrite('gauge-%s-bw.%s' %(gauge_number, file_type),gray)

    #detect circles
    #restricting the search from 35-48% of the possible radii gives fairly good results across different samples.  Remember that
    #these are pixel values which correspond to the possible radii search range.
    circles = cv2.HoughCircles(gray, cv2.HOUGH_GRADIENT, 1, 20, np.array([]), 100, 50, int(height*0.35), int(height*0.48))
    # average found circles, found it to be more accurate than trying to tune HoughCircles parameters to get just the right one
    a, b, c = circles.shape
    x,y,r = avg_circles(circles, b)

    #draw center and circle
    cv2.circle(img, (x, y), r, (0, 0, 255), 3, cv2.LINE_AA)  # draw circle
    cv2.circle(img, (x, y), 2, (0, 255, 0), 3, cv2.LINE_AA)  # draw center of circle

    #for testing, output circles on image
    #cv2.imwrite('gauge-%s-circles.%s' % (gauge_number, file_type), img)


    #for calibration, plot lines from center going out at every 10 degrees and add marker
    #for i from 0 to 36 (every 10 deg)

    '''
    goes through the motion of a circle and sets x and y values based on the set separation spacing.  Also adds text to each
    line.  These lines and text labels serve as the reference point for the user to enter
    NOTE: by default this approach sets 0/360 to be the +x axis (if the image has a cartesian grid in the middle), the addition
    (i+9) in the text offset rotates the labels by 90 degrees so 0/360 is at the bottom (-y in cartesian).  So this assumes the
    gauge is aligned in the image, but it can be adjusted by changing the value of 9 to something else.
    '''
    separation = 10.0 #in degrees
    interval = int(360 / separation)
    p1 = np.zeros((interval,2))  #set empty arrays
    p2 = np.zeros((interval,2))
    p_text = np.zeros((interval,2))
    text_offset_x = 10
    text_offset_y = 5
    for i in range(0,interval):
        for j in range(0,2):
            if (j%2==0):
                p1[i][j] = x + 0.9 * r * np.cos(separation * i * 3.14 / 180) #point for lines
            else:
                p1[i][j] = y + 0.9 * r * np.sin(separation * i * 3.14 / 180)
    
    for i in range(0, interval):
        for j in range(0, 2):
            if (j % 2 == 0):
                p2[i][j] = x + r * np.cos(separation * i * 3.14 / 180)
                p_text[i][j] = x - text_offset_x + 1.2 * r * np.cos((separation) * (i+9) * 3.14 / 180) #point for text labels, i+9 rotates the labels by 90 degrees
            else:
                p2[i][j] = y + r * np.sin(separation * i * 3.14 / 180)
                p_text[i][j] = y + text_offset_y + 1.2* r * np.sin((separation) * (i+9) * 3.14 / 180)  # point for text labels, i+9 rotates the labels by 90 degrees

    #add the lines and labels to the image
    for i in range(0,interval):
        cv2.line(img, (int(p1[i][0]), int(p1[i][1])), (int(p2[i][0]), int(p2[i][1])),(0, 255, 0), 2)
        cv2.putText(img, '%s' %(int(i*separation)), (int(p_text[i][0]), int(p_text[i][1])), cv2.FONT_HERSHEY_SIMPLEX, 0.3,(0,0,0),1,cv2.LINE_AA)

    cv2.imwrite('gauge-%s-calibration.%s' % (gauge_number, file_type), img)
    
    #get user input on min, max, values, and units
    print('gauge number: %s' %gauge_number)
  #  min_angle = raw_input('Min angle (lowest possible angle of dial) - in degrees: ') #the lowest possible angle
  #  max_angle = raw_input('Max angle (highest possible angle) - in degrees: ') #highest possible angle
  #  min_value = raw_input('Min value: ') #usually zero
  #  max_value = raw_input('Max value: ') #maximum reading of the gauge
  #  units = raw_input('Enter units: ')

    #for testing purposes: hardcode and comment out raw_inputs above
    # min_angle = 45
    # max_angle = 320
    # min_value = 0
    # max_value = 200
    # units = "PSI"

    # return min_angle, max_angle, min_value, max_value, units, x, y, r
    return x, y, r

# def get_current_value(img, min_angle, max_angle, min_value, max_value, x, y, r, gauge_number, file_type):

#     #for testing purposes
#     #img = cv2.imread('gauge-%s.%s' % (gauge_number, file_type))

#     gray2 = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

#     # Set threshold and maxValue
#     thresh = 175
#     maxValue = 255

#     # for testing purposes, found cv2.THRESH_BINARY_INV to perform the best
#     # th, dst1 = cv2.threshold(gray2, thresh, maxValue, cv2.THRESH_BINARY);
#     # th, dst2 = cv2.threshold(gray2, thresh, maxValue, cv2.THRESH_BINARY_INV);
#     # th, dst3 = cv2.threshold(gray2, thresh, maxValue, cv2.THRESH_TRUNC);
#     # th, dst4 = cv2.threshold(gray2, thresh, maxValue, cv2.THRESH_TOZERO);
#     # th, dst5 = cv2.threshold(gray2, thresh, maxValue, cv2.THRESH_TOZERO_INV);
#     # cv2.imwrite('gauge-%s-dst1.%s' % (gauge_number, file_type), dst1)
#     # cv2.imwrite('gauge-%s-dst2.%s' % (gauge_number, file_type), dst2)
#     # cv2.imwrite('gauge-%s-dst3.%s' % (gauge_number, file_type), dst3)
#     # cv2.imwrite('gauge-%s-dst4.%s' % (gauge_number, file_type), dst4)
#     # cv2.imwrite('gauge-%s-dst5.%s' % (gauge_number, file_type), dst5)

#     # apply thresholding which helps for finding lines
#     th, dst2 = cv2.threshold(gray2, thresh, maxValue, cv2.THRESH_BINARY_INV);

#     # found Hough Lines generally performs better without Canny / blurring, though there were a couple exceptions where it would only work with Canny / blurring
#     #dst2 = cv2.medianBlur(dst2, 5)
#     #dst2 = cv2.Canny(dst2, 50, 150)
#     #dst2 = cv2.GaussianBlur(dst2, (5, 5), 0)

#     # for testing, show image after thresholding
#     cv2.imwrite('gauge-%s-tempdst2.%s' % (gauge_number, file_type), dst2)

#     # find lines
#     minLineLength = 10
#     maxLineGap = 0
#     # lines = cv2.HoughLinesP(image=dst2, rho=3, theta=np.pi / 180, threshold=100,minLineLength=minLineLength, maxLineGap=0)  # rho is set to 3 to detect more lines, easier to get more then filter them out later
#     lines = cv2.HoughLinesP(image=dst2, rho=1, theta=np.pi / 180, threshold=50, minLineLength=minLineLength, maxLineGap=5)
#     #for testing purposes, show all found lines
#     # for i in range(0, len(lines)):
#     #   for x1, y1, x2, y2 in lines[i]:
#     #      cv2.line(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
#     #      cv2.imwrite('gauge-%s-lines-test.%s' %(gauge_number, file_type), img)

#     # remove all lines outside a given radius
#     final_line_list = []
#     #print "radius: %s" %r

#     diff1LowerBound = 0.15 #diff1LowerBound and diff1UpperBound determine how close the line should be from the center
#     diff1UpperBound = 0.7
#     diff2LowerBound = 0.5 #diff2LowerBound and diff2UpperBound determine how close the other point of the line should be to the outside of the gauge
#     diff2UpperBound = 1.0
#     for i in range(0, len(lines)):
#         for x1, y1, x2, y2 in lines[i]:
#             diff1 = dist_2_pts(x, y, x1, y1)  # x, y is center of circle
#             diff2 = dist_2_pts(x, y, x2, y2)  # x, y is center of circle
#             #set diff1 to be the smaller (closest to the center) of the two), makes the math easier
#             if (diff1 > diff2):
#                 temp = diff1
#                 diff1 = diff2
#                 diff2 = temp
#             # check if line is within an acceptable range
#             if (((diff1<diff1UpperBound*r) and (diff1>diff1LowerBound*r) and (diff2<diff2UpperBound*r)) and (diff2>diff2LowerBound*r)):
#                 line_length = dist_2_pts(x1, y1, x2, y2)
#                 # add to final list
#                 final_line_list.append([x1, y1, x2, y2])
#     print(f"Jumlah garis terdeteksi setelah filter: {len(final_line_list)}")
#     #testing only, show all lines after filtering
#     # for i in range(0,len(final_line_list)):
#     #     x1 = final_line_list[i][0]
#     #     y1 = final_line_list[i][1]
#     #     x2 = final_line_list[i][2]
#     #     y2 = final_line_list[i][3]
#     #     cv2.line(img, (x1, y1), (x2, y2), (0, 255, 0), 2)

#     # assumes the first line is the best one
#     x1 = final_line_list[0][0]
#     y1 = final_line_list[0][1]
#     x2 = final_line_list[0][2]
#     y2 = final_line_list[0][3]
#     cv2.line(img, (x1, y1), (x2, y2), (0, 255, 0), 2)

#     #for testing purposes, show the line overlayed on the original image
#     #cv2.imwrite('gauge-1-test.jpg', img)
#     cv2.imwrite('gauge-%s-lines-2.%s' % (gauge_number, file_type), img)

#     #find the farthest point from the center to be what is used to determine the angle
#     dist_pt_0 = dist_2_pts(x, y, x1, y1)
#     dist_pt_1 = dist_2_pts(x, y, x2, y2)
#     if (dist_pt_0 > dist_pt_1):
#         x_angle = x1 - x
#         y_angle = y - y1
#     else:
#         x_angle = x2 - x
#         y_angle = y - y2
#     # take the arc tan of y/x to find the angle
#     res = np.arctan(np.divide(float(y_angle), float(x_angle)))
#     #np.rad2deg(res) #coverts to degrees

#     # print x_angle
#     # print y_angle
#     # print res
#     # print np.rad2deg(res)

#     #these were determined by trial and error
#     res = np.rad2deg(res)
#     print("res",res)
#     if x_angle > 0 and y_angle > 0:  #in quadrant I
#         final_angle = 270 - res
#     if x_angle < 0 and y_angle > 0:  #in quadrant II
#         final_angle = 90 - res
#     if x_angle < 0 and y_angle < 0:  #in quadrant III
#         final_angle = 90 - res
#     if x_angle > 0 and y_angle < 0:  #in quadrant IV
#         final_angle = 270 - res

#     #print final_angle
#     print("final angle:", final_angle)
#     old_min = float(min_angle)
#     old_max = float(max_angle)

#     new_min = float(min_value)
#     new_max = float(max_value)

#     old_value = final_angle

#     old_range = (old_max - old_min) #275
#     new_range = (new_max - new_min) 
#     new_range2 = (old_value - old_min)
#     new_value = new_min + ((old_value - old_min) / old_range) * (new_max-new_min)
#     # new_value = new_min + ((new_range2 / new_range2) * new_max)
    
#     return new_value 

def dist_2_pts(x1, y1, x2, y2):
    return math.hypot(x2 - x1, y2 - y1)

def get_current_value(img, min_angle, max_angle, min_value, max_value, x, y, r, gauge_number, file_type):
    gray2 = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Adaptive thresholding untuk pencahayaan lebih baik
    # dst2 = cv2.adaptiveThreshold(
    #     gray2, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
    #     cv2.THRESH_BINARY_INV, 11, 2
    # )

    # 1. Gaussian blur untuk mengurangi noise
    blurred = cv2.GaussianBlur(gray2, (5, 5), 0)

    # 2. Adaptive thresholding dengan blockSize dan C yang lebih responsif
    dst2 = cv2.adaptiveThreshold(
        blurred, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV,
        blockSize=15,  # lebih besar dari 11, bisa menangani area terang/gelap lebih luas
        C=3            # konstan pengurang, lebih besar = hasil lebih terang
    )

    # 3. (Opsional) Morphological opening untuk hilangkan noise kecil
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
    dst2 = cv2.morphologyEx(dst2, cv2.MORPH_OPEN, kernel)

    cv2.imwrite(f'gauge-{gauge_number}-threshold.{file_type}', dst2)

  
    # lines = cv2.HoughLinesP(image=dst2, rho=3, theta=np.pi / 180, threshold=100,minLineLength=10, maxLineGap=0)

    # Deteksi garis
    lines = cv2.HoughLinesP(
        image=dst2, rho=1, theta=np.pi / 180,
        threshold=50, minLineLength=10, maxLineGap=5
    )
    # lines = cv2.HoughLinesP(image=dst2, rho=3, theta=np.pi / 180, threshold=100,minLineLength=minLineLength, maxLineGap=0)  # rho is set to 3 to detect more lines, easier to get more then filter them out later


    if lines is None:
        print("❌ Tidak ada garis terdeteksi.")
        return None

    final_line_list = []

    # Radius bounds
    diff1LowerBound = 0.15
    diff1UpperBound = 0.45
    diff2LowerBound = 0.5
    diff2UpperBound = 1.0

    for i in range(len(lines)):
        for x1, y1, x2, y2 in lines[i]:
            diff1 = dist_2_pts(x, y, x1, y1)
            diff2 = dist_2_pts(x, y, x2, y2)
            if diff1 > diff2:
                diff1, diff2 = diff2, diff1

            if (diff1 < diff1UpperBound * r and diff1 > diff1LowerBound * r and
                diff2 < diff2UpperBound * r and diff2 > diff2LowerBound * r):
                final_line_list.append([x1, y1, x2, y2])

    print(f"Jumlah garis terdeteksi setelah filter: {len(final_line_list)}")

    if not final_line_list:
        print("❌ Tidak ada garis valid terdeteksi.")
        return None

    # Ambil garis terpanjang
    longest_line = max(
        final_line_list,
        key=lambda line: dist_2_pts(line[0], line[1], line[2], line[3])
    )
    x1, y1, x2, y2 = longest_line

    # Debug: tampilkan semua garis
    debug_img = img.copy()
    # for lx1, ly1, lx2, ly2 in final_line_list:
    #     cv2.line(debug_img, (lx1, ly1), (lx2, ly2), (255, 0, 0), 1)
    cv2.line(debug_img, (x1, y1), (x2, y2), (0, 255, 0), 2)  # Jarum utama
    cv2.imwrite(f'gauge-{gauge_number}-lines.{file_type}', debug_img)

    # Hitung sudut berdasarkan titik terjauh
    dist_pt_0 = dist_2_pts(x, y, x1, y1)
    dist_pt_1 = dist_2_pts(x, y, x2, y2)
    if (dist_pt_0 > dist_pt_1):
        x_angle = x1 - x
        y_angle = y - y1
    else:
        x_angle = x2 - x
        y_angle = y - y2
    # take the arc tan of y/x to find the angle
    res = np.arctan(np.divide(float(y_angle), float(x_angle)))
    #np.rad2deg(res) #coverts to degrees

    # print x_angle
    # print y_angle
    # print res
    # print np.rad2deg(res)

    #these were determined by trial and error
    res = np.rad2deg(res)
    print("res",res)
    if x_angle > 0 and y_angle > 0:  #in quadrant I
        final_angle = 270 - res
    if x_angle < 0 and y_angle > 0:  #in quadrant II
        final_angle = 90 - res
    if x_angle < 0 and y_angle < 0:  #in quadrant III
        final_angle = 90 - res
    if x_angle > 0 and y_angle < 0:  #in quadrant IV
        final_angle = 270 - res

    #print final_angle
    print("final angle:", final_angle)
    old_min = float(min_angle)
    old_max = float(max_angle)

    new_min = float(min_value)
    new_max = float(max_value)

    old_value = final_angle

    old_range = (old_max - old_min) #275
    new_range = (new_max - new_min) 
    new_range2 = (old_value - old_min)
    new_value = new_min + ((old_value - old_min) / old_range) * (new_max-new_min)
    # new_value = new_min + ((new_range2 / new_range2) * new_max)
    
    return new_value 

# def main():
#     gauge_number = 1
#     file_type='jpg'
#     # name the calibration image of your gauge 'gauge-#.jpg', for example 'gauge-5.jpg'.  It's written this way so you can easily try multiple images
#     min_angle, max_angle, min_value, max_value, units, x, y, r = calibrate_gauge(gauge_number, file_type)

#     #feed an image (or frame) to get the current value, based on the calibration, by default uses same image as calibration
#     img = cv2.imread('gauge/gauge-%s.%s' % (gauge_number, file_type))
#     val = get_current_value(img, min_angle, max_angle, min_value, max_value, x, y, r, gauge_number, file_type)
#     print("Current reading: %s %s" %(val, units))


def prepare_input(image_path):
  input_data = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
  input_data = cv2.resize(input_data, (200, 31))
  input_data = input_data[np.newaxis]
  input_data = np.expand_dims(input_data, 3)
  input_data = input_data.astype('float32')/255
  return input_data

def predict(image_path, model_path):
  interpreter = tf.lite.Interpreter(model_path=model_path)
  interpreter.allocate_tensors()

  input_data = prepare_input(image_path)

  # Get input and output tensors.
  input_details = interpreter.get_input_details()
  output_details = interpreter.get_output_details()

  interpreter.set_tensor(input_details[0]['index'], input_data)
  interpreter.invoke()

  output = interpreter.get_tensor(output_details[0]['index'])
  return output

def read_and_predict(image, model_path):
    if not os.path.isfile(image):
        raise FileNotFoundError(f'{image} does not exist')

    result = predict(image, model_path)
    text = "".join(alphabet[index] for index in result[0] if index not in [blank_index, -1])
    return text

def terserrat(image):
    image_path = image
    # Load gambar
    image = cv2.imread(image_path)

    # Konversi ke grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Threshold untuk memperjelas
    _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # Simpan hasil preprocess jika ingin cek
    # cv2.imwrite("assets/preprocessed.jpg", thresh)

    # Gunakan pytesseract untuk OCR
    custom_config = r'--oem 3 --psm 6 -c tessedit_char_whitelist=0123456789:'
    text = pytesseract.image_to_string(thresh, config=custom_config)

    print("Hasil OCR:")
    # print(text.strip())
    text = text.strip()
    return text


def read_7seg_display(image_path):
    img = cv2.imread(image_path)
    if img is None:
        print(f"Error: Gambar tidak ditemukan di {image_path}")
        return

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    _, thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # Invert warna agar background hitam dan angka putih
    inverted = cv2.bitwise_not(thresh)

    # Cari contour dari digit
    contours, _ = cv2.findContours(inverted, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Gabungkan bounding box semua contour
    x_min, y_min, x_max, y_max = img.shape[1], img.shape[0], 0, 0
    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        if w > 5 and h > 10:  # Filter noise kecil
            x_min = min(x_min, x)
            y_min = min(y_min, y)
            x_max = max(x_max, x + w)
            y_max = max(y_max, y + h)

    # Crop ROI digit
    roi = inverted[y_min:y_max, x_min:x_max]

    # Tampilkan ROI untuk verifikasi
    cv2.imshow("ROI Digit", roi)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

    # OCR Tesseract
    config = r'--psm 7 --oem 3 -c tessedit_char_whitelist=0123456789:'
    text = pytesseract.image_to_string(roi, config=config).strip()
    print("Hasil OCR:", text)
    return text

def detection_gauge(image):
    image_path = image
# Load gambar
    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Blur dan deteksi tepi
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blurred, 50, 150)

    # Temukan kontur
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Ambil kontur terbesar (diasumsikan objek utama)
    largest_contour = max(contours, key=cv2.contourArea)
    x, y, w, h = cv2.boundingRect(largest_contour)

    # Crop gambar
    cropped = img[y-12:y+h+15, x-12:x+w+10]

    # Simpan hasil crop
    output_path = "gauge/gauge-1.jpg"
    cv2.imwrite(output_path, cropped)
    # print(f"Gambar hasil crop disimpan di: {output_path}")

def detection_digital(image):
    image_path = image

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
    # output_path = "cropped_display_only.jpg"

    output_path = image
    cv2.imwrite(output_path, cropped_display)
    # print(f"Hasil crop display disimpan di: {output_path}")
def detection_gauge_digital_setengah(image):
    image_path = image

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
    # plt.imshow(cv2.cvtColor(img_with_box, cv2.COLOR_BGR2RGB))
    # plt.axis("off")
    # plt.title("Bounding Box")
    # plt.show()

    # Crop objek dari gambar
    cropped = img[y:y+h, x:x+w]

    # Simpan hasil crop
    output_path = image
    # darker = cv2.convertScaleAbs(cropped, alpha=1.0, beta=-70)
    cv2.imwrite(output_path, cropped)
    # print(f"Hasil crop disimpan di: {output_path}")

    # Tampilkan hasil crop
    # plt.imshow(cv2.cvtColor(cropped, cv2.COLOR_BGR2RGB))
    # plt.axis("off")
    # plt.title("Hasil Crop")
    # plt.show()
def add_circles(image):
    image_path = image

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
    shadow_thickness = 100  # << Ditebalkan dari sebelumnya
    cv2.circle(outline_3d, (center[0] + shadow_offset[0], center[1] + shadow_offset[1]), radius, shadow_color, shadow_thickness)

    # --- Step 2: Gambar highlight (outline utama) ---
    highlight_color = (255, 255, 255)  # putih
    highlight_thickness = 2
    cv2.circle(outline_3d, center, radius, highlight_color, highlight_thickness)

    # --- Step 3: Gabungkan outline 3D ke gambar asli ---
    combined = cv2.addWeighted(output, 1.0, outline_3d, 1.0, 0)

    # Tampilkan hasil
    # plt.imshow(cv2.cvtColor(combined, cv2.COLOR_BGR2RGB))
    # plt.axis("off")
    # plt.title("Gauge dengan Outline 3D (Bayangan Tebal)")
    # plt.show()

    # Simpan hasil dengan resize
    resized = cv2.resize(combined, (153, 152))
    cv2.imwrite(image, resized)
    # print("Hasil disimpan sebagai: gauge_with_3d_outline.jpg")

def main():
    capture_photos(interval=10)
    # folder_path = "gauge"  # Folder tempat gambar disimpan
    # process_gauge_images(folder_path)
    # read_7seg_display("gauge/gauge-3.jpg")
    # file_type = "jpg"  # Ekstensi file gambar yang akan dibaca

    # Periksa apakah folder ada
    # if not os.path.exists(folder_path):
    #     print(f"Error: Folder '{folder_path}' tidak ditemukan!")
    #     return

    # # Ambil semua file dalam folder dengan ekstensi yang sesuai
    # # image_files = [f for f in os.listdir(folder_path) if "gauge" in f.lower() and f.endswith(f".{file_type}")]
    # image_files = [f for f in os.listdir(folder_path) if "gauge-" in f.lower() and f.lower().endswith(f".{file_type}") and int(f.split('-')[1].split('.')[0]) <= 1]
    
    # if not image_files:
    #     print(f"Tidak ada gambar dengan ekstensi .{file_type} di folder '{folder_path}'")
    #     return

    # for image_file in image_files:
    #     image_path = os.path.join(folder_path, image_file)

    #     print(f"\n📷 Memproses gambar: {image_file}")
    #     img = cv2.imread(image_path)

    #     if img is None:
    #         print(f"❌ Gagal membaca {image_file}, lewati...")
    #         continue

    #     # Ambil nomor gauge dari nama file (misalnya 'gauge-1.jpg' → nomor 1)
    #     gauge_number = int(image_file.split('-')[1].split('.')[0])

    #     # Kalibrasi gauge
    #     # Ambil nilai hasil kalibrasi
    #     # min_angle, max_angle, min_value, max_value, units, x, y, r = calibrate_gauge(gauge_number, file_type)
    #     x, y, r = calibrate_gauge(gauge_number, file_type)

    #     # Data statis sebagai backup jika calibrate_gauge tidak valid
    #     data = {
    #         "min_angle": (45, 45, 45, 50, 80, 45),
    #         "max_angle": (310, 315, 315, 300, 285, 315),
    #         "min_value": (0, 0, 0, -1, 50, -30),
    #         "max_value": (100, 1000, 500, 0, -50, 30),
    #         "units": ("%", "psu", "PSI", "C", "C","C")
    #     }

    #     # Pastikan gauge_number dalam range sebelum mengakses data
    #     # if 0 <= gauge_number < len(data["min_angle"]):
    #     min_angle = data["min_angle"][gauge_number-1]
    #     max_angle = data["max_angle"][gauge_number-1]
    #     min_value = data["min_value"][gauge_number-1]
    #     max_value = data["max_value"][gauge_number-1]
    #     units = data["units"][gauge_number-1]
    #     # else:
    #     #     print(f"Warning: gauge_number {gauge_number} out of range, using calibrated values.")

  
    #     # Hitung nilai gauge
    #     val = get_current_value(img, min_angle, max_angle, min_value, max_value, x, y, r, gauge_number, file_type)

    #     # Data untuk disimpan
    #     now = datetime.datetime.now()
    #     date_string = now.strftime("%Y-%m-%d %H:%M:%S")
    #     data = {'Date': [date_string],
    #         'Gauge Number 1': [f"{float(int(val * 100) / 100)} {units}"]}

    #     # Membuat DataFrame
    #     df = pd.DataFrame(data)

    #     # Menyimpan ke Excel
    #     excel_file = "gauge_readings.xlsx"
    #     # Jika file sudah ada, tambahkan data ke sheet yang ada
    #     if os.path.exists(excel_file):
    #         # Membaca file yang sudah ada
    #         existing_df = pd.read_excel(excel_file)

    #         # Menambahkan data baru ke DataFrame yang sudah ada
    #         df = pd.concat([existing_df, df], ignore_index=True)

    #     df.to_excel(excel_file, index=False)
    #     print(f"✅ Data disimpan ke {excel_file}")
    #     print(f"✅ Bacaan saat ini: {val} {units}")

if __name__ == "__main__":
    main()

   	