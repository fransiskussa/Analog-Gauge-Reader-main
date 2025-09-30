from inference_sdk import InferenceHTTPClient

# import the inference-sdk
# from inference_sdk import InferenceHTTPClient

# initialize the client
CLIENT = InferenceHTTPClient(
    api_url="https://serverless.roboflow.com",
    api_key="1bvJI04Tqd14t6ltmKV0"
)

# infer on a local image
result = CLIENT.infer("image.png", model_id="ocrscale-yjz2w/1")


# result = CLIENT.infer("images.jpg", model_id="ocrscale/2")
# print(result)
# Ambil prediksi yang hanya berupa angka
digit_preds = [pred for pred in result["predictions"] if pred["class"].isdigit()]

# Urutkan berdasarkan posisi x (kiri ke kanan)
digit_preds_sorted = sorted(digit_preds, key=lambda x: x["x"])

# Ambil hanya angka dari hasil yang sudah diurutkan
digits = [pred["class"] for pred in digit_preds_sorted]
print(digits)