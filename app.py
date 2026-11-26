from flask import Flask, request, jsonify
import cv2
import numpy as np

app = Flask(__name__)

# רשימת הסירות המאושרות
approved_boats = {
    "BOAT_001": True,
    "BOAT_002": False,
    "BOAT_003": True
}

@app.route("/")
def home():
    return "Marina QR Server is running!"

@app.route("/scan", methods=["POST"])
def scan_qr():

    if "image" not in request.files:
        return jsonify({"error": "No image received"}), 400

    file = request.files["image"]

    image_bytes = np.frombuffer(file.read(), np.uint8)
    image = cv2.imdecode(image_bytes, cv2.IMREAD_COLOR)

    if image is None:
        return jsonify({"error": "Invalid image"}), 400

    detector = cv2.QRCodeDetector()
    qr_data, points, _ = detector.detectAndDecode(image)

    if not qr_data:
        return jsonify({
            "status": "NOT_FOUND",
            "message": "QR code not detected"
        })

    authorized = approved_boats.get(qr_data, False)

    return jsonify({
        "boat_id": qr_data,
        "status": "APPROVED" if authorized else "DENIED"
    })
