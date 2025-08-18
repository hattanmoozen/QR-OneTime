import os
import uuid
import csv
import io
import zipfile
import qrcode
from flask import Flask, send_file, abort

app = Flask(__name__)

# معرفة إذا السيرفر شغال على Render
BASE_URL = os.environ.get("BASE_URL", "http://localhost:5000")
QR_FOLDER = "qrs"
DATA_FILE = "qr_data.csv"

# إنشاء مجلد الباركودات
os.makedirs(QR_FOLDER, exist_ok=True)

# تحميل بيانات QR السابقة
qr_data = {}
if os.path.exists(DATA_FILE):
    with open(DATA_FILE, newline='', encoding="utf-8") as f:
        reader = csv.reader(f)
        qr_data = {row[0]: row[1] for row in reader}

@app.route("/generate-now")
def generate_qrs():
    global qr_data
    qr_data = {}
    for i in range(1, 451):
        token = uuid.uuid4().hex
        qr_data[token] = "new"
        qr_img = qrcode.make(f"{BASE_URL}/scan/{token}")
        qr_img.save(f"{QR_FOLDER}/qr_{i:03}.png")

    # حفظ البيانات
    with open(DATA_FILE, "w", newline='', encoding="utf-8") as f:
        writer = csv.writer(f)
        for token, status in qr_data.items():
            writer.writerow([token, status])

    return f"✅ تم إنشاء 450 باركود - حمّلهم من {BASE_URL}/download/zip"

@app.route("/scan/<token>")
def scan_qr(token):
    if token not in qr_data:
        abort(404)
    if qr_data[token] == "used":
        return send_file("used.jpg", mimetype="image/jpeg")
    qr_data[token] = "used"
    with open(DATA_FILE, "w", newline='', encoding="utf-8") as f:
        writer = csv.writer(f)
        for t, status in qr_data.items():
            writer.writerow([t, status])
    return send_file("success.jpg", mimetype="image/jpeg")

@app.route("/download/zip")
def download_zip():
    mem_file = io.BytesIO()
    with zipfile.ZipFile(mem_file, "w") as zf:
        for filename in os.listdir(QR_FOLDER):
            zf.write(os.path.join(QR_FOLDER, filename), filename)
    mem_file.seek(0)
    return send_file(mem_file, as_attachment=True, download_name="qrs.zip")

@app.route("/download/csv")
def download_csv():
    return send_file(DATA_FILE, as_attachment=True)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
