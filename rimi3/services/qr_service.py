import os
import qrcode
from config import Config

def generate_printer_qr(printer_id, domain):
    target_url = f"{domain.rstrip('/')}/scan/{printer_id}"
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(target_url)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    qr_filename = f"printer_{printer_id}.png"
    qr_path = os.path.join(Config.QRCODES_DIR, qr_filename)
    img.save(qr_path)
    return f"qrcodes/{qr_filename}"