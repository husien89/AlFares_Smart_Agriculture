"""
Module: mobile_diagnosis.py
Description: Handles camera capture, disease diagnosis simulation, 
             PDF report generation, and QR code creation for AlFares Smart Agri.
"""

import os
import datetime
import random
import uuid
import qrcode
from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import cv2

# مسار حفظ الملفات المؤقتة
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMP_FOLDER = os.path.join(BASE_DIR, "temp_uploads")
REPORTS_FOLDER = os.path.join(BASE_DIR, "reports")

os.makedirs(TEMP_FOLDER, exist_ok=True)
os.makedirs(REPORTS_FOLDER, exist_ok=True)


class MobileCameraManager:
    """
    Class to handle camera operations on mobile devices.
    In a real Kivy/Flutter app, this would interface with native camera APIs.
    Here we simulate capturing an image from the device.
    """
    
    def __init__(self):
        self.camera_active = False
        self.last_frame = None

    def start_camera(self):
        self.camera_active = True
        return {"status": "camera_started", "message": "Camera feed initialized"}

    def stop_camera(self):
        self.camera_active = False
        return {"status": "camera_stopped"}

    def capture_image(self, filename=None):
        if not self.camera_active:
            raise Exception("Camera is not active")
        
        if filename is None:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"plant_{timestamp}.jpg"
        
        filepath = os.path.join(TEMP_FOLDER, filename)
        
        # محاكاة حفظ الصورة (في التطبيق الحقيقي سيتم التقاط الإطار الفعلي)
        # سننشئ صورة فارغة للتجربة
        img = Image.new('RGB', (640, 480), color='white')
        img.save(filepath)
        
        self.last_frame = filepath
        return {
            "status": "image_captured",
            "filepath": filepath,
            "filename": filename
        }


class DiseaseDiagnosisEngine:
    """
    Simulates an AI model that analyzes plant images to detect diseases.
    """
    
    COMMON_DISEASES = [
        "Leaf Blight", 
        "Powdery Mildew", 
        "Healthy Plant", 
        "Root Rot", 
        "Nutrient Deficiency"
    ]
    
    @staticmethod
    def analyze_image(image_path: str) -> dict:
        """
        Analyzes the provided image path and returns a diagnosis result.
        """
        # محاكاة تأخير المعالجة
        import time
        time.sleep(1) 
        
        # اختيار مرض عشوائي للتجربة
        predicted_disease = random.choice(DiseaseDiagnosisEngine.COMMON_DISEASES)
        confidence = round(random.uniform(0.85, 0.99), 2)
        
        # توصيات علاجية بسيطة
        recommendations = {
            "Leaf Blight": "Apply fungicide and remove infected leaves.",
            "Powdery Mildew": "Increase airflow and apply sulfur-based spray.",
            "Healthy Plant": "Continue current watering and fertilization schedule.",
            "Root Rot": "Reduce watering and improve soil drainage.",
            "Nutrient Deficiency": "Apply NPK fertilizer specific to deficiency."
        }
        
        return {
            "disease": predicted_disease,
            "confidence": confidence,
            "recommendation": recommendations.get(predicted_disease, "Consult an agronomist."),
            "date": datetime.datetime.now().isoformat()
        }


class ReportGenerator:
    """
    Generates professional PDF reports and QR codes for each diagnosis.
    """
    
    @staticmethod
    def generate_pdf_report(diagnosis_data: dict, image_path: str, output_filename: str = None) -> str:
        if output_filename is None:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"report_{timestamp}.pdf"
            
        output_path = os.path.join(REPORTS_FOLDER, output_filename)
        
        c = canvas.Canvas(output_path, pagesize=A4)
        width, height = A4
        
        # Header
        c.setFont("Helvetica-Bold", 20)
        c.drawString(50, height - 50, "AlFares Smart Agriculture Report")
        
        # Date
        c.setFont("Helvetica", 12)
        c.drawString(50, height - 80, f"Date: {diagnosis_data['date']}")
        c.drawString(50, height - 100, f"Report ID: {uuid.uuid4()}")
        
        # Diagnosis Details
        y_pos = height - 150
        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, y_pos, f"Disease Detected: {diagnosis_data['disease']}")
        y_pos -= 30
        c.setFont("Helvetica", 12)
        c.drawString(50, y_pos, f"Confidence Level: {diagnosis_data['confidence'] * 100}%")
        y_pos -= 30
        c.drawString(50, y_pos, f"Recommendation: {diagnosis_data['recommendation']}")
        
        # Insert Image (if it exists)
        if os.path.exists(image_path):
            try:
                # Resize image to fit page nicely
                img_width = 200
                img_height = 150
                img_reader = ImageReader(image_path)
                c.drawImage(img_reader, 50, y_pos - 200, width=img_width, height=img_height, preserveAspectRatio=True)
            except Exception as e:
                c.drawString(50, y_pos - 200, f"[Image Error: {str(e)}]")
        
        # Generate QR Code for this report
        qr_data = f"ReportID:{output_filename}|Disease:{diagnosis_data['disease']}"
        qr_path = os.path.join(TEMP_FOLDER, "qr_code.png")
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(qr_data)
        qr.make(fit=True)
        img_qr = qr.make_image(fill_color="black", back_color="white")
        img_qr.save(qr_path)
        
        # Draw QR on PDF
        c.drawImage(qr_path, width - 150, 50, width=100, height=100)
        
        c.save()
        return output_path

    @staticmethod
    def generate_qr_only(data_string: str, filename: str = "qr_output.png") -> str:
        qr_path = os.path.join(TEMP_FOLDER, filename)
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(data_string)
        qr.make(fit=True)
        img_qr = qr.make_image(fill_color="black", back_color="white")
        img_qr.save(qr_path)
        return qr_path


# --- Main Execution Logic (Simulating Mobile Flow) ---

def run_mobile_workflow():
    print("📱 Starting Mobile Workflow...")
    
    # 1. Camera Capture
    cam = MobileCameraManager()
    cam.start_camera()
    capture_result = cam.capture_image()
    img_path = capture_result["filepath"]
    print(f"✅ Image Captured: {img_path}")
    
    # 2. Diagnosis
    print("🔍 Analyzing plant health...")
    diagnosis = DiseaseDiagnosisEngine.analyze_image(img_path)
    print(f"🦠 Result: {diagnosis['disease']} ({diagnosis['confidence']*100}% Confidence)")
    
    # 3. Generate PDF & QR
    print("📄 Generating PDF Report...")
    pdf_path = ReportGenerator.generate_pdf_report(diagnosis, img_path)
    print(f"✅ PDF Report saved at: {pdf_path}")
    
    # 4. Generate standalone QR
    qr_link = f"https://alfares-agri.com/reports/{os.path.basename(pdf_path)}"
    qr_path = ReportGenerator.generate_qr_only(qr_link)
    print(f"✅ QR Code generated at: {qr_path}")
    
    return pdf_path, qr_path

if __name__ == "__main__":
    run_mobile_workflow()
