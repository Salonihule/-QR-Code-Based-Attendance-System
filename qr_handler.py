"""
QR Code Handler Module
Handles QR code generation and decoding
"""

import qrcode
import base64
import json
from io import BytesIO
import numpy as np
from datetime import datetime

# Lazy import for optional dependencies
PYZBAR_AVAILABLE = None
CV2_AVAILABLE = None

def _check_pyzbar():
    """Late binding check for pyzbar availability"""
    global PYZBAR_AVAILABLE
    if PYZBAR_AVAILABLE is not None:
        return PYZBAR_AVAILABLE
    
    try:
        from pyzbar.pyzbar import decode  # noqa: F401
        PYZBAR_AVAILABLE = True
    except Exception as e:
        PYZBAR_AVAILABLE = False
        print(f"Warning: pyzbar not available ({type(e).__name__}). QR decoding will be limited.")
    
    return PYZBAR_AVAILABLE

def _check_cv2():
    """Late binding check for cv2 availability"""
    global CV2_AVAILABLE
    if CV2_AVAILABLE is not None:
        return CV2_AVAILABLE
    
    try:
        import cv2  # noqa: F401
        CV2_AVAILABLE = True
    except Exception as e:
        CV2_AVAILABLE = False
        print(f"Warning: opencv-python not available ({type(e).__name__}). Webcam scanning will be disabled.")
    
    return CV2_AVAILABLE


# ==================== QR CODE GENERATION ====================

def generate_qr_code(data, version=1, box_size=10, border=4):
    """
    Generate QR code and return as base64 encoded image
    Args:
        data (str or dict): Data to encode in QR code
        version (int): QR code version (1-40)
        box_size (int): Size of each box in pixels
        border (int): Border size in boxes
    Returns:
        str: Base64 encoded QR code image
    """
    try:
        # Convert dict to JSON string if necessary
        if isinstance(data, dict):
            data = json.dumps(data)
        
        # Generate QR code
        qr = qrcode.QRCode(
            version=version,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=box_size,
            border=border,
        )
        qr.add_data(data)
        qr.make(fit=True)
        
        # Create image
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Convert image to base64
        img_buffer = BytesIO()
        img.save(img_buffer, format='PNG')
        img_buffer.seek(0)
        img_base64 = base64.b64encode(img_buffer.getvalue()).decode('utf-8')
        
        return img_base64
    
    except Exception as e:
        raise Exception(f"Error generating QR code: {str(e)}")


def generate_attendance_qr(subject_id, subject_code, teacher_id, batch=None, date=None, time=None):
    """
    Generate QR code for attendance marking
    Args:
        subject_id (int): Subject ID
        subject_code (str): Subject code
        teacher_id (int): Teacher ID
        batch (str): Batch identifier
        date (str): Session date
        time (str): Class time
    Returns:
        str: Base64 encoded QR code image
    """
    if not teacher_id:
        raise ValueError('Teacher ID is required to generate attendance QR code')

    data = {
        'type': 'classroom_session',
        'subject_id': subject_id,
        'subject_code': subject_code,
        'teacher_id': teacher_id,
        'batch': batch,
        'date': date or str(datetime.utcnow().date()),
        'time': time or '',
        'timestamp': str(datetime.utcnow())
    }
    return generate_qr_code(data)


# ==================== QR CODE DECODING ====================

def decode_qr_code(image_path_or_data):
    """
    Decode QR code from image file or base64 encoded data
    Args:
        image_path_or_data (str): File path or base64 encoded image data
    Returns:
        dict: Decoded QR data or None if no QR code found
    """
    if not _check_pyzbar():
        return {'error': 'pyzbar not installed'}
    
    try:
        from PIL import Image
        from pyzbar.pyzbar import decode as pyzbar_decode
        
        # Load image
        if image_path_or_data.startswith('data:image'):
            # Handle base64 encoded image
            image_data = image_path_or_data.split(',')[1]
            image_bytes = base64.b64decode(image_data)
            image = Image.open(BytesIO(image_bytes))
        else:
            # Load from file path
            image = Image.open(image_path_or_data)
        
        # Decode QR codes in image
        decoded_objects = pyzbar_decode(image)
        
        if decoded_objects:
            qr_data = decoded_objects[0].data.decode('utf-8')
            
            # Try to parse as JSON
            try:
                result = json.loads(qr_data)
                return result
            except:
                # Return as plain string if not JSON
                return {'data': qr_data, 'raw': qr_data}
        
        return None
    
    except Exception as e:
        raise Exception(f"Error decoding QR code: {str(e)}")


def scan_qr_from_webcam(timeout=30):
    """
    Scan QR code using webcam
    Args:
        timeout (int): Timeout in seconds
    Returns:
        dict: Decoded QR data or None if timeout
    """
    if not _check_cv2():
        return {'error': 'opencv-python not installed'}
    if not _check_pyzbar():
        return {'error': 'pyzbar not installed'}
    
    try:
        import cv2
        from pyzbar.pyzbar import decode as pyzbar_decode

        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            raise Exception("Cannot open webcam")
        
        start_time = __import__('time').time()
        
        while True:
            ret, frame = cap.read()
            
            if not ret:
                break
            
            # Decode QR codes
            decoded_objects = pyzbar_decode(frame)
            
            if decoded_objects:
                qr_data = decoded_objects[0].data.decode('utf-8')
                cap.release()
                cv2.destroyAllWindows()
                
                # Try to parse as JSON
                try:
                    result = json.loads(qr_data)
                    return result
                except:
                    return {'data': qr_data}
            
            # Check timeout
            if __import__('time').time() - start_time > timeout:
                cap.release()
                cv2.destroyAllWindows()
                return None
            
            # Display frame
            cv2.imshow('QR Code Scanner', frame)
            
            # Break on 'q' press
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
        return None
    
    except Exception as e:
        if 'cap' in locals():
            cap.release()
        try:
            import cv2
            cv2.destroyAllWindows()
        except Exception:
            pass
        raise Exception(f"Error scanning QR code: {str(e)}")