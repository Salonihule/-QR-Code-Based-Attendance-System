"""
Database Models for QR Code Attendance System
Defines tables for Users, Students, Teachers, Admins, and Attendance Records
CLASSROOM-ONLY ATTENDANCE: Teachers mark attendance, not students
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from flask_bcrypt import Bcrypt

db = SQLAlchemy()
bcrypt = Bcrypt()

# ==================== TEACHER MODEL ====================

class Teacher(db.Model):
    """Teacher model"""
    __tablename__ = 'teachers'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(15), default='')
    department = db.Column(db.String(100), default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    subjects = db.relationship('Subject', backref='teacher', lazy=True, cascade='all, delete-orphan')
    attendance_records = db.relationship('AttendanceRecord', backref='teacher_obj', 
                                        foreign_keys='AttendanceRecord.teacher_id', lazy=True)
    qr_codes = db.relationship('QRCode', backref='teacher_obj', lazy=True)
    attendance_sessions = db.relationship('AttendanceSession', backref='teacher_obj', lazy=True)
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
    
    def check_password(self, password):
        """Check if provided password matches hash"""
        return bcrypt.check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<Teacher {self.name}>'

# ==================== STUDENT MODEL ====================

class Student(db.Model):
    """Student model with password support for login"""
    __tablename__ = 'students'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    enrollment_id = db.Column(db.String(50), unique=True, nullable=False)
    batch = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(15), default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    attendance_records = db.relationship('AttendanceRecord', backref='student', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set password for student"""
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
    
    def check_password(self, password):
        """Verify provided password matches stored hash"""
        return bcrypt.check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<Student {self.name} ({self.enrollment_id})>'

# ==================== ADMIN MODEL ====================

class Admin(db.Model):
    """Admin model"""
    __tablename__ = 'admins'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(15), default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
    
    def check_password(self, password):
        """Check if provided password matches hash"""
        return bcrypt.check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<Admin {self.name}>'

# ==================== SUBJECT MODEL ====================

class Subject(db.Model):
    """Subject model"""
    __tablename__ = 'subjects'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    code = db.Column(db.String(20), unique=True, nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('teachers.id'), nullable=False)
    description = db.Column(db.Text, default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    attendance_records = db.relationship('AttendanceRecord', backref='subject', lazy=True, cascade='all, delete-orphan')
    qr_codes = db.relationship('QRCode', backref='subject', lazy=True, cascade='all, delete-orphan')
    attendance_sessions = db.relationship('AttendanceSession', backref='subject', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Subject {self.code}: {self.name}>'

# ==================== QR CODE MODEL ====================

class QRCode(db.Model):
    """QR Code data model - stores QR codes generated for classroom sessions"""
    __tablename__ = 'qr_codes'
    
    id = db.Column(db.Integer, primary_key=True)
    qr_hash = db.Column(db.String(255), unique=True, nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('teachers.id'), nullable=False)
    attendance_date = db.Column(db.Date, nullable=False)
    class_time = db.Column(db.String(10), default='')
    batch_for = db.Column(db.String(20), default='')
    qr_image = db.Column(db.Text, nullable=True)  # Base64 encoded image
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    attendance_records = db.relationship('AttendanceRecord', backref='qr_code', lazy=True)
    attendance_sessions = db.relationship('AttendanceSession', backref='qr_code', lazy=True)
    
    def __repr__(self):
        return f'<QRCode {self.qr_hash[:8]}...>'

# ==================== ATTENDANCE SESSION MODEL ====================

class AttendanceSession(db.Model):
    """Attendance session - tracks a single class session"""
    __tablename__ = 'attendance_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('teachers.id'), nullable=False)
    session_date = db.Column(db.Date, nullable=False)
    class_time = db.Column(db.String(10), default='')
    batch = db.Column(db.String(20), default='')
    classroom_location = db.Column(db.String(100), default='')
    qr_code_id = db.Column(db.Integer, db.ForeignKey('qr_codes.id'), nullable=True)
    total_students = db.Column(db.Integer, default=0)
    present_students = db.Column(db.Integer, default=0)
    absent_students = db.Column(db.Integer, default=0)
    late_students = db.Column(db.Integer, default=0)
    session_status = db.Column(db.String(20), default='active')  # 'active', 'completed', 'cancelled'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime, nullable=True)
    
    def __repr__(self):
        return f'<AttendanceSession {self.id} - {self.session_date}>'

# ==================== ATTENDANCE RECORD MODEL ====================

class AttendanceRecord(db.Model):
    """Attendance Record - CLASSROOM ONLY (teacher marks attendance)"""
    __tablename__ = 'attendance_records'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('teachers.id'), nullable=False)
    qr_code_id = db.Column(db.Integer, db.ForeignKey('qr_codes.id'), nullable=True)
    attendance_date = db.Column(db.Date, nullable=False)
    class_time = db.Column(db.String(10), default='')
    status = db.Column(db.String(20), default='present')  # 'present', 'absent', 'late', 'leave'
    marked_by_teacher = db.Column(db.String(120), nullable=False)  # Teacher name
    batch = db.Column(db.String(20), default='')
    classroom_location = db.Column(db.String(100), default='')
    notes = db.Column(db.Text, default='')
    marked_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<AttendanceRecord {self.student_id} - {self.status}>'

# ==================== BATCH CONFIGURATION MODEL ====================

class BatchConfiguration(db.Model):
    """Batch configuration table"""
    __tablename__ = 'batch_configuration'
    
    id = db.Column(db.Integer, primary_key=True)
    batch_name = db.Column(db.String(20), unique=True, nullable=False)
    start_year = db.Column(db.Integer)
    end_year = db.Column(db.Integer)
    total_students = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Batch {self.batch_name}>'

# ==================== USER SESSIONS MODEL ====================

class UserSession(db.Model):
    """Track user logins"""
    __tablename__ = 'user_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    user_role = db.Column(db.String(20), nullable=False)
    token = db.Column(db.String(500), unique=True, nullable=False)
    login_at = db.Column(db.DateTime, default=datetime.utcnow)
    logout_at = db.Column(db.DateTime, nullable=True)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.Text)
    
    def __repr__(self):
        return f'<UserSession {self.user_id} - {self.user_role}>'