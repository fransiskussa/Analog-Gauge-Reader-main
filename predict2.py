import numpy as np
import tensorflow as tf
import cv2
from object_detection.utils import label_map_util
from object_detection.utils import visualization_utils as vis_util
from imutils import contours
import imutils
from keras.models import load_model

# Paths to model and label map
# PATH_TO_FROZEN_GRAPH = r'Capstone_project_2\inference_graph\frozen_inference_graph.pb'
# PATH_TO_LABELS = r'Capstone_project_2\training\labelmap.pbtxt'

# # Load the TensorFlow model
# detection_graph = tf.compat.v1.Graph()
# with detection_graph.as_default():
#     od_graph_def = tf.compat.v1.GraphDef()
#     with tf.io.gfile.GFile(PATH_TO_FROZEN_GRAPH, 'rb') as fid:
#         serialized_graph = fid.read()
#         od_graph_def.ParseFromString(serialized_graph)
#         tf.import_graph_def(od_graph_def, name='')

# # Load label map
# category_index = label_map_util.create_category_index_from_labelmap(PATH_TO_LABELS, use_display_name=True)

# Function to run inference
def run_inference_for_single_image(image, graph):
    with graph.as_default():
        with tf.compat.v1.Session() as sess:
            tensor_dict = {}
            ops = tf.compat.v1.get_default_graph().get_operations()
            all_tensor_names = {output.name for op in ops for output in op.outputs}
            for key in ['num_detections', 'detection_boxes', 'detection_scores', 'detection_classes']:
                tensor_name = key + ':0'
                if tensor_name in all_tensor_names:
                    tensor_dict[key] = tf.compat.v1.get_default_graph().get_tensor_by_name(tensor_name)
            image_tensor = tf.compat.v1.get_default_graph().get_tensor_by_name('image_tensor:0')

            # Run inference
            output_dict = sess.run(tensor_dict, feed_dict={image_tensor: np.expand_dims(image, 0)})

            # Convert outputs to appropriate types
            output_dict['num_detections'] = int(output_dict['num_detections'][0])
            output_dict['detection_classes'] = output_dict['detection_classes'][0].astype(np.uint8)
            output_dict['detection_boxes'] = output_dict['detection_boxes'][0]
            output_dict['detection_scores'] = output_dict['detection_scores'][0]
            return output_dict

# Load input image
input_image_file_name = '0f3Ab.jpg'
image_np = cv2.imread(input_image_file_name)

# Run detection
output_dict = run_inference_for_single_image(image_np, detection_graph)

# Visualize detection results
vis_util.visualize_boxes_and_labels_on_image_array(
    image_np,
    output_dict['detection_boxes'],
    output_dict['detection_classes'],
    output_dict['detection_scores'],
    category_index,
    use_normalized_coordinates=True,
    line_thickness=2
)

# Display the detection results
cv2.imshow('Object Detection', cv2.resize(image_np, (800, 600)))
cv2.waitKey(0)
cv2.destroyAllWindows()

# Extract coordinates of detected objects
min_score_thresh = 0.5
coordinates = []
for i in range(output_dict['num_detections']):
    if output_dict['detection_scores'][i] > min_score_thresh:
        box = output_dict['detection_boxes'][i]
        coordinates.append(box)

# Crop and process the detected region
if coordinates:
    height, width, _ = image_np.shape
    ymin, xmin, ymax, xmax = coordinates[0]
    ymin, xmin, ymax, xmax = int(ymin * height), int(xmin * width), int(ymax * height), int(xmax * width)
    crop_img = image_np[ymin:ymax, xmin:xmax]
    crop_img = cv2.resize(crop_img, (600, 100))

    # Convert to grayscale and apply preprocessing
    gray = cv2.cvtColor(crop_img, cv2.COLOR_BGR2GRAY)
    blur = cv2.fastNlMeansDenoising(gray, None, 10, 10, 7, 21)
    thresh = cv2.adaptiveThreshold(blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)

    # Find contours
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
    dilation = cv2.dilate(thresh, kernel, iterations=2)
    cnts = cv2.findContours(dilation, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cnts = imutils.grab_contours(cnts)
    digitCnts = [c for c in cnts if cv2.boundingRect(c)[3] >= 35]

    # Sort contours from left to right
    digitCnts = contours.sort_contours(digitCnts, method="left-to-right")[0]

    # Load the digit recognition model
    model = load_model('model_2.h5')

    # Recognize digits
    op_dig = []
    for c in digitCnts:
        (x, y, w, h) = cv2.boundingRect(c)
        digit = dilation[y:y + h, x:x + w]
        digit = cv2.resize(digit, (48, 68))
        digit = np.expand_dims(digit, axis=(0, -1))
        prediction = model.predict_classes(digit)
        op_dig.append(prediction[0])

    # Print recognized digits
    print("Recognized Digits:", ''.join(map(str, op_dig)))
