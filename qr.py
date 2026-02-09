import cv2
from pyzbar.pyzbar import decode
from pdf2image import convert_from_path
import numpy as np
import webbrowser
import json
import base64

pdf_path = r"C:\Users\moinc\Downloads\Qr-scanner-main\Qr-scanner-main\assets\systemgenerate.pdf"
# Path to Poppler's bin directory. If you extracted Poppler elsewhere, update this.
poppler_path = r"C:\Users\moinc\Downloads\Release-25.12.0-0\poppler-25.12.0\Library\bin"

def scan_qr_from_pdf(pdf_path):
    # Convert PDF to images
    pages = convert_from_path(pdf_path, dpi=300, poppler_path=poppler_path)
    opened_urls = set()  # Set to keep track of already opened URLs
    
    for i, page in enumerate(pages):
        # Convert PIL image to a NumPy array for OpenCV
        img = np.array(page)
        
        # Convert RGB to BGR (OpenCV uses BGR format)
        img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
        
        # Decode the QR code
        qr_codes = decode(img)
        
        if qr_codes:
            for qr_code in qr_codes:
                data = qr_code.data.decode('utf-8')

                # Try to parse data as JSON
                parsed = None
                try:
                    parsed = json.loads(data)
                except Exception:
                    # Try to decode JWT-like payload (header.payload.signature)
                    if data.count('.') >= 2:
                        try:
                            _, payload, _ = data.split('.', 2)
                            padding = '=' * (-len(payload) % 4)
                            payload_bytes = base64.urlsafe_b64decode(payload + padding)
                            parsed = json.loads(payload_bytes.decode('utf-8'))
                        except Exception:
                            parsed = None
                    else:
                        # Try to base64-decode the entire string and parse JSON
                        try:
                            payload = data
                            padding = '=' * (-len(payload) % 4)
                            decoded = base64.urlsafe_b64decode(payload + padding)
                            parsed = json.loads(decoded.decode('utf-8'))
                        except Exception:
                            parsed = None

                if parsed is not None:
                    print(f"QR Code Data (Page {i+1}) parsed JSON:")
                    print(json.dumps(parsed, indent=2, ensure_ascii=False))
                else:
                    print(f"QR Code Data (Page {i+1}): {data}")
                    # If it's a URL, open it once
                    if data.startswith("http://") or data.startswith("https://"):
                        if data not in opened_urls:
                            webbrowser.open(data)
                            opened_urls.add(data)
                    else:
                        print(f"Scanned QR code on Page {i+1} is not a URL.")
        else:
            print(f"No QR code found on Page {i+1}.")

scan_qr_from_pdf(pdf_path)
