"""
Generates a QR code image encoding a batch's traceability code and
saves it under static/uploads/qrcodes/. Returns the path stored on
ChemicalBatch.qr_code_path (relative to the static/ folder, for use
with url_for('static', filename=...)).
"""
import os
import qrcode
from flask import current_app


def generate_qr_code(batch_code: str) -> str:
    qr_dir = os.path.join(current_app.config["UPLOAD_FOLDER"], "qrcodes")
    os.makedirs(qr_dir, exist_ok=True)

    filename = f"{batch_code}.png"
    filepath = os.path.join(qr_dir, filename)

    img = qrcode.make(batch_code)
    img.save(filepath)

    # relative path from the /static folder, for templates/url_for
    return os.path.join("uploads", "qrcodes", filename)
