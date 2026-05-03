

from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
from datetime import datetime, date
import os
from dotenv import load_dotenv
import hashlib
import json
from pathlib import Path

load_dotenv()

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///attendance.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize and configure extensions
# db and bcrypt are defined in models.py so we import them here and bind to app
from flask_bcrypt import Bcrypt

from models import db, bcrypt

# bind extensions to Flask app
with app.app_context():
    db.init_app(app)
    bcrypt.init_app(app)
CORS(app)

# Import remaining models and helper functions AFTER db has been initialized
from models import Teacher, Student, Admin, Subject, AttendanceRecord, QRCode, AttendanceSession, BatchConfiguration
from auth import authenticate_teacher, authenticate_student, authenticate_admin, generate_token, token_required, role_required
from qr_handler import generate_qr_code, generate_attendance_qr, decode_qr_code
from attendance import mark_attendance_by_teacher, get_attendance_report, get_session_attendance, get_student_attendance, get_class_attendance

# Create database tables
with app.app_context():
    db.create_all()
    print("✓ Database tables created/verified")

# ==================== FRONTEND ROUTES ====================

@app.route('/')
def index():
    """Serve the main frontend application"""
    return render_template('index.html')

@app.route('/static/<path:filename>')
def serve_static(filename):
    """Serve static files (CSS, JS, images)"""
    return send_from_directory(os.path.join(os.path.dirname(__file__), 'static'), filename)

# ==================== AUTHENTICATION ROUTES ====================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'success': True,
        'message': 'QR Attendance System is running',
        'timestamp': datetime.now().isoformat()
    }), 200

@app.route('/api/login/teacher', methods=['POST'])
def login_teacher():
    """Teacher login endpoint"""
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        # validate email format ends with .com when email contains '@'
        if email and '@' in email and not email.lower().endswith('.com'):
            return jsonify({'success': False, 'message': 'Email must end with .com'}), 400
        
        teacher = authenticate_teacher(email, password)
        if teacher:
            token = generate_token(teacher.id, 'teacher')
            return jsonify({
                'success': True,
                'token': token,
                'user': {
                    'id': teacher.id,
                    'teacher_id': teacher.id,
                    'name': teacher.name,
                    'email': teacher.email,
                    'role': 'teacher'
                }
            }), 200
        
        return jsonify({'success': False, 'message': 'Invalid credentials'}), 401
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/login/student', methods=['POST'])
def login_student():
    """Student login endpoint (email/enrollment + password)"""
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        # enforce .com rule for actual email addresses (ignore pure enrollment IDs without @)
        if email and '@' in email and not email.lower().endswith('.com'):
            return jsonify({'success': False, 'message': 'Email must end with .com'}), 400
        
        student = authenticate_student(email, password)
        if student:
            token = generate_token(student.id, 'student')
            return jsonify({
                'success': True,
                'token': token,
                'user': {
                    'id': student.id,
                    'student_id': student.id,
                    'name': student.name,
                    'email': student.email,
                    'enrollment_id': student.enrollment_id,
                    'batch': student.batch,
                    'role': 'student'
                }
            }), 200
        
        return jsonify({'success': False, 'message': 'Invalid credentials'}), 401
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/login/admin', methods=['POST'])
def login_admin():
    """Admin login endpoint"""
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        if email and '@' in email and not email.lower().endswith('.com'):
            return jsonify({'success': False, 'message': 'Email must end with .com'}), 400
        
        admin = authenticate_admin(email, password)
        if admin:
            token = generate_token(admin.id, 'admin')
            return jsonify({
                'success': True,
                'token': token,
                'user': {
                    'id': admin.id,
                    'admin_id': admin.id,
                    'name': admin.name,
                    'email': admin.email,
                    'role': 'admin'
                }
            }), 200
        
        return jsonify({'success': False, 'message': 'Invalid credentials'}), 401
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/qr/scan-attendance', methods=['POST'])
def scan_attendance_qr():
    """Scan QR code for attendance marking (Student scans teacher's QR)"""
    try:
        data = request.get_json()
        qr_data = data.get('qr_data')
        student_id = data.get('student_id')
        
        if not qr_data or not student_id:
            return jsonify({'success': False, 'message': 'QR data and student ID required'}), 400
        
        # Parse QR data
        try:
            qr_info = json.loads(qr_data) if isinstance(qr_data, str) else qr_data
        except:
            return jsonify({'success': False, 'message': 'Invalid QR code format'}), 400
        
        # Verify QR code type
        qr_type = qr_info.get('type')
        if qr_type not in ['classroom_session', 'attendance']:
            return jsonify({'success': False, 'message': 'Invalid QR code type'}), 400
        
        # Extract session information
        subject_id = qr_info.get('subject_id')
        teacher_id = qr_info.get('teacher_id')
        batch = qr_info.get('batch')
        session_date = qr_info.get('date') or str(date.today())
        class_time = qr_info.get('time') or ''
        
        if not all([subject_id, teacher_id, batch]):
            return jsonify({'success': False, 'message': 'Incomplete QR code data'}), 400
        
        # Verify student belongs to this batch
        student = Student.query.get(student_id)
        if not student:
            return jsonify({'success': False, 'message': 'Student not found'}), 404
        
        if student.batch != batch:
            return jsonify({'success': False, 'message': 'Student not in this batch'}), 403
        
        # Check if attendance already marked for today
        existing = AttendanceRecord.query.filter_by(
            student_id=student_id,
            subject_id=subject_id,
            attendance_date=date.today()
        ).first()
        
        if existing:
            return jsonify({
                'success': False,
                'message': 'Attendance already marked for today',
                'already_marked': True,
                'status': existing.status
            }), 400
        
        # Mark attendance
        result = mark_attendance_by_teacher(
            student_id=student_id,
            subject_id=subject_id,
            teacher_id=teacher_id,
            status='present',
            notes='Marked via QR scan',
            classroom_location='QR Session'
        )
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Attendance marked successfully via QR scan',
                'subject': qr_info.get('subject_code', 'Unknown'),
                'teacher': 'Teacher',
                'time': class_time,
                'date': session_date
            }), 200
        else:
            return jsonify(result), 400
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/qr/decode', methods=['POST'])
def decode_qr():
    """Decode QR code from image data"""
    try:
        data = request.get_json()
        image_data = data.get('image_data')
        
        if not image_data:
            return jsonify({'success': False, 'message': 'Image data required'}), 400
        
        decoded_data = decode_qr_code(image_data)
        
        if 'error' in decoded_data:
            return jsonify({'success': False, 'message': decoded_data['error']}), 400
        
        return jsonify({
            'success': True,
            'decoded_data': decoded_data
        }), 200
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/qr/generate-session', methods=['POST'])
def generate_session_qr():
    """Generate QR code for a classroom attendance session (Teacher only)"""
    try:
        data = request.get_json()
        subject_id = data.get('subject_id')
        batch = data.get('batch')
        class_time = data.get('class_time')
        teacher_id = data.get('teacher_id')
        
        if not teacher_id:
            return jsonify({'success': False, 'message': 'Teacher ID is required'}), 400
        
        # Verify subject exists
        subject = Subject.query.get(subject_id)
        if not subject:
            return jsonify({'success': False, 'message': 'Subject not found'}), 400
        
        # Verify teacher exists
        teacher = Teacher.query.get(teacher_id)
        if not teacher:
            return jsonify({'success': False, 'message': 'Teacher not found'}), 400
        
        # Create QR data and generate QR code image
        qr_data = {
            'type': 'classroom_session',
            'subject_id': subject_id,
            'subject_code': subject.code,
            'teacher_id': teacher_id,
            'batch': batch,
            'date': str(date.today()),
            'time': class_time,
            'timestamp': str(datetime.utcnow())
        }
        
        qr_image = generate_attendance_qr(
            subject_id,
            subject.code,
            teacher_id,
            batch=batch,
            date=str(date.today()),
            time=class_time
        )
        
        qr_hash = hashlib.sha256(json.dumps(qr_data).encode()).hexdigest()[:16]
        
        qr_record = QRCode(
            qr_hash=qr_hash,
            subject_id=subject_id,
            teacher_id=teacher_id,
            attendance_date=date.today(),
            class_time=class_time,
            batch_for=batch,
            qr_image=qr_image,
            is_active=True
        )
        
        db.session.add(qr_record)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'QR code generated for classroom session',
            'qr_image': qr_image,
            'qr_id': qr_record.id,
            'qr_hash': qr_hash
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

# ==================== ATTENDANCE ROUTES ====================

@app.route('/api/attendance/start-session', methods=['POST'])
def start_attendance_session():
    """Teacher starts a new classroom attendance session"""
    try:
        data = request.get_json()
        teacher_id = data.get('teacher_id')
        subject_id = data.get('subject_id')
        batch = data.get('batch')
        class_time = data.get('class_time')
        classroom_location = data.get('classroom_location', '')
        
        # Verify teacher and subject
        teacher = Teacher.query.get(teacher_id)
        subject = Subject.query.get(subject_id)
        
        if not teacher:
            return jsonify({'success': False, 'message': 'Teacher not found'}), 400
        if not subject:
            return jsonify({'success': False, 'message': 'Subject not found'}), 400
        
        # Get all students in this batch
        students = Student.query.filter_by(batch=batch).all()
        
        # Create attendance session
        session = AttendanceSession(
            subject_id=subject_id,
            teacher_id=teacher_id,
            session_date=date.today(),
            class_time=class_time,
            batch=batch,
            classroom_location=classroom_location,
            total_students=len(students),
            session_status='active'
        )
        
        db.session.add(session)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Attendance session started',
            'session_id': session.id,
            'total_students': len(students),
            'students': [{
                'id': s.id,
                'name': s.name,
                'enrollment_id': s.enrollment_id
            } for s in students]
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/attendance/mark-classroom', methods=['POST'])
def mark_classroom_attendance():
    """Teacher marks attendance for students in classroom"""
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        student_id = data.get('student_id')
        status = data.get('status', 'present')
        teacher_id = data.get('teacher_id')
        notes = data.get('notes', '')
        
        # Verify session exists
        session = AttendanceSession.query.get(session_id)
        if not session:
            return jsonify({'success': False, 'message': 'Session not found'}), 400
        
        # Check if already marked
        existing = AttendanceRecord.query.filter_by(
            student_id=student_id,
            subject_id=session.subject_id,
            attendance_date=date.today()
        ).first()
        
        if existing:
            return jsonify({
                'success': False,
                'message': 'Attendance already marked for this student',
                'already_marked': True
            }), 400
        
        # Mark attendance
        result = mark_attendance_by_teacher(
            student_id=student_id,
            subject_id=session.subject_id,
            teacher_id=teacher_id,
            status=status,
            notes=notes,
            classroom_location=session.classroom_location
        )
        
        if result['success']:
            # Update session statistics
            session.present_students = AttendanceRecord.query.filter_by(
                subject_id=session.subject_id,
                attendance_date=date.today(),
                status='present'
            ).count()
            session.absent_students = AttendanceRecord.query.filter_by(
                subject_id=session.subject_id,
                attendance_date=date.today(),
                status='absent'
            ).count()
            session.late_students = AttendanceRecord.query.filter_by(
                subject_id=session.subject_id,
                attendance_date=date.today(),
                status='late'
            ).count()
            db.session.commit()
            
            return jsonify(result), 200
        else:
            return jsonify(result), 400
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/attendance/bulk-mark', methods=['POST'])
def bulk_mark_attendance():
    """Teacher marks attendance for multiple students at once"""
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        attendance_list = data.get('attendance_list')
        teacher_id = data.get('teacher_id')
        
        session = AttendanceSession.query.get(session_id)
        if not session:
            return jsonify({'success': False, 'message': 'Session not found'}), 400
        
        marked_count = 0
        failed_count = 0
        results = []
        
        for attendance_item in attendance_list:
            try:
                result = mark_attendance_by_teacher(
                    student_id=attendance_item['student_id'],
                    subject_id=session.subject_id,
                    teacher_id=teacher_id,
                    status=attendance_item.get('status', 'present'),
                    notes=attendance_item.get('notes', ''),
                    classroom_location=session.classroom_location
                )
                if result['success']:
                    marked_count += 1
                else:
                    failed_count += 1
                results.append(result)
            except Exception as e:
                failed_count += 1
                results.append({'success': False, 'message': str(e)})
        
        # Update session statistics
        session.present_students = AttendanceRecord.query.filter_by(
            subject_id=session.subject_id,
            attendance_date=date.today(),
            status='present'
        ).count()
        session.absent_students = AttendanceRecord.query.filter_by(
            subject_id=session.subject_id,
            attendance_date=date.today(),
            status='absent'
        ).count()
        session.late_students = AttendanceRecord.query.filter_by(
            subject_id=session.subject_id,
            attendance_date=date.today(),
            status='late'
        ).count()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Marked {marked_count} students, {failed_count} failed',
            'marked_count': marked_count,
            'failed_count': failed_count,
            'results': results
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/attendance/end-session', methods=['POST'])
def end_attendance_session():
    """Teacher ends the attendance session"""
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        
        session = AttendanceSession.query.get(session_id)
        if not session:
            return jsonify({'success': False, 'message': 'Session not found'}), 400
        
        session.session_status = 'completed'
        session.completed_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Attendance session completed',
            'session_id': session.id,
            'total_students': session.total_students,
            'present': session.present_students,
            'absent': session.absent_students,
            'late': session.late_students
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/attendance/report', methods=['GET'])
def get_attendance_report_endpoint():
    """Get attendance report for students or classes"""
    try:
        student_id = request.args.get('student_id', type=int)
        subject_id = request.args.get('subject_id', type=int)
        teacher_id = request.args.get('teacher_id', type=int)
        batch = request.args.get('batch')
        
        report = get_attendance_report(
            student_id=student_id,
            subject_id=subject_id,
            teacher_id=teacher_id,
            batch=batch
        )
        
        return jsonify({
            'success': True,
            'report': report
        }), 200
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/attendance/session/<int:session_id>', methods=['GET'])
def get_session_details(session_id):
    """Get detailed attendance for a session"""
    try:
        session = AttendanceSession.query.get(session_id)
        if not session:
            return jsonify({'success': False, 'message': 'Session not found'}), 404
        
        attendance_records = AttendanceRecord.query.filter_by(
            subject_id=session.subject_id,
            attendance_date=session.session_date
        ).all()
        
        records = [{
            'id': r.id,
            'student_name': r.student.name if r.student else None,
            'enrollment_id': r.student.enrollment_id if r.student else None,
            'status': r.status,
            'marked_at': r.marked_at.isoformat() if r.marked_at else None
        } for r in attendance_records]
        
        return jsonify({
            'success': True,
            'session': {
                'id': session.id,
                'date': session.session_date.isoformat() if session.session_date else None,
                'time': session.class_time,
                'batch': session.batch,
                'classroom': session.classroom_location,
                'total_students': session.total_students,
                'present': session.present_students,
                'absent': session.absent_students,
                'late': session.late_students,
                'status': session.session_status
            },
            'attendances': records
        }), 200
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

# ==================== STUDENT MANAGEMENT ROUTES ====================

@app.route('/api/students', methods=['GET'])
def get_students():
    """Get all students"""
    try:
        students = Student.query.all()
        student_list = [{
            'id': s.id,
            'name': s.name,
            'enrollment_id': s.enrollment_id,
            'batch': s.batch,
            'email': s.email,
            'phone': s.phone
        } for s in students]
        
        return jsonify({
            'success': True,
            'students': student_list
        }), 200
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/students/add', methods=['POST'])
def add_student():
    """Add a new student"""
    try:
        data = request.get_json()
        
        # Check if student already exists
        existing = Student.query.filter_by(enrollment_id=data['enrollment_id']).first()
        if existing:
            return jsonify({'success': False, 'message': 'Student already exists'}), 400
        
        student = Student(
            name=data['name'],
            enrollment_id=data['enrollment_id'],
            batch=data['batch'],
            email=data.get('email', ''),
            phone=data.get('phone', '')
        )
        
        db.session.add(student)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Student added successfully',
            'student_id': student.id
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

# ==================== SUBJECT MANAGEMENT ROUTES ====================

@app.route('/api/subjects', methods=['GET'])
def get_subjects():
    """Get all subjects"""
    try:
        subjects = Subject.query.all()
        subject_list = [{
            'id': s.id,
            'name': s.name,
            'code': s.code,
            'teacher_id': s.teacher_id,
            'teacher_name': s.teacher.name if s.teacher else None
        } for s in subjects]
        
        return jsonify({
            'success': True,
            'subjects': subject_list
        }), 200
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

# ==================== TEACHER MANAGEMENT ROUTES ====================

@app.route('/api/teachers', methods=['GET'])
def get_teachers():
    """Get all teachers"""
    try:
        teachers = Teacher.query.all()
        teacher_list = [{
            'id': t.id,
            'name': t.name,
            'email': t.email,
            'department': t.department
        } for t in teachers]
        
        return jsonify({
            'success': True,
            'teachers': teacher_list
        }), 200
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

# ==================== BATCHES ROUTE ====================

@app.route('/api/batches', methods=['GET'])
def get_batches():
    """Get all available batches"""
    try:
        # Get unique batches from students
        batches = db.session.query(Student.batch).distinct().all()
        batch_list = [b[0] for b in batches if b[0]]
        
        # If no batches in database, return default batches
        if not batch_list:
            batch_list = ['2021-2025', '2022-2026', '2023-2027', '2024-2028']
        
        return jsonify({
            'success': True,
            'batches': batch_list
        }), 200
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'success': False, 'message': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return jsonify({'success': False, 'message': 'Internal server error'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)