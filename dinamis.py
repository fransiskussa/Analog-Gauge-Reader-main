import cv2
import numpy as np
import argparse

def detect_gauge(image_path, min_angle, max_angle, min_value, max_value, units):
    # Load image
    img = cv2.imread(image_path)
    if img is None:
        print("Error: Image not found!")
        return
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Detect circle using Hough Transform
    circles = cv2.HoughCircles(gray, cv2.HOUGH_GRADIENT, dp=1.2, minDist=30,
                               param1=50, param2=30, minRadius=50, maxRadius=150)
    
    if circles is None:
        print("Error: No circles detected!")
        return
    
    # Extract the main gauge circle
    circles = np.uint16(np.around(circles))
    x, y, r = circles[0][0]
    
    # Draw detected circle
    cv2.circle(img, (x, y), r, (0, 255, 0), 2)
    
    # Detect edges and lines
    edges = cv2.Canny(gray, 50, 150)
    lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=100, minLineLength=30, maxLineGap=10)
    
    if lines is None:
        print("Error: No lines detected!")
        return
    
    # Find the longest line (needle)
    needle = max(lines, key=lambda line: np.linalg.norm(line[0][:2] - line[0][2:]))
    x1, y1, x2, y2 = needle[0]
    
    # Draw the needle
    cv2.line(img, (x1, y1), (x2, y2), (0, 0, 255), 2)
    
    # Compute angle of needle relative to vertical axis
    angle = np.arctan2(y1 - y2, x2 - x1) * 180 / np.pi
    
    # Normalize angle based on gauge calibration
    normalized_angle = np.interp(angle, [min_angle, max_angle], [min_value, max_value])
    
    # Display result
    print(f"Gauge Reading: {normalized_angle:.2f} {units}")
    
    cv2.imshow("Gauge Detection", img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Analog Gauge Detection using OpenCV")
    parser.add_argument("image_path", type=str, help="Path to the gauge image")
    parser.add_argument("--min_angle", type=float, default=-90, help="Minimum angle of gauge needle")
    parser.add_argument("--max_angle", type=float, default=90, help="Maximum angle of gauge needle")
    parser.add_argument("--min_value", type=float, default=0, help="Minimum value of gauge scale")
    parser.add_argument("--max_value", type=float, default=100, help="Maximum value of gauge scale")
    parser.add_argument("--units", type=str, default="units", help="Measurement units")
    
    args = parser.parse_args()
    detect_gauge(args.image_path, args.min_angle, args.max_angle, args.min_value, args.max_value, args.units)
