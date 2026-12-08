from flask import Flask, request, jsonify, render_template # ייבוא כלים נחוצים מספריית פלאסק

import cv2 # ייבוא ספרייה לזיהוי ועיבוד תמונות של קוד קיו-אר

import numpy as np # ייבוא ספרייה ליצירת נתוני תמונה לפענוח בהמשך 

app = Flask(__name__) #יצירת אפליקציית שרת

# מילון המכיל את מזהי הסירות ואת ההרשאות שלהן(מורשית או לא מורשית)
approved_boats = {
    "BOAT_001": True,
    "BOAT_002": False,
    "BOAT_003": True
}

# הגדרת קוד הבית של השרת
@app.route("/")
def home():

    # הצגת טופס ריק עם ערכי ברירת מחדל להודעות
    return render_template(
    "index.html",
    submitted=False,
    error_message=None
    )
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
