"""
Setup Script for QR Code Attendance System
Initializes database with sample data
"""

from app import app, db
from models import Teacher, Student, Admin, Subject, BatchConfiguration
from datetime import datetime

def init_database():
    """Initialize database and create tables"""
    with app.app_context():
        # Drop all tables (comment out if you want to preserve data)
        # db.drop_all()
        # Create all tables fresh
        db.create_all()
        print("✓ Database tables created successfully")

def add_sample_teachers():
    """Add sample teachers to database"""
    with app.app_context():
        # Check if teachers already exist
        if Teacher.query.count() > 0:
            print("✓ Teachers already exist, skipping...")
            return
        
        teachers = [
            {
                'name': 'Dr. Rajesh Kumar',
                'email': 'rajesh.kumar@university.com',
                'password': 'teacher123',
                'phone': '9876543210',
                'department': 'Computer Science'
            },
            {
                'name': 'Prof. Priya Singh',
                'email': 'priya.singh@university.com',
                'password': 'teacher123',
                'phone': '9876543211',
                'department': 'Electronics'
            },
            {
                'name': 'Dr. Amit Patel',
                'email': 'amit.patel@university.com',
                'password': 'teacher123',
                'phone': '9876543212',
                'department': 'Mechanical'
            }
        ]
        
        for teacher_data in teachers:
            teacher = Teacher(
                name=teacher_data['name'],
                email=teacher_data['email'],
                phone=teacher_data['phone'],
                department=teacher_data['department']
            )
            teacher.set_password(teacher_data['password'])
            db.session.add(teacher)
        
        db.session.commit()
        print(f"✓ Added {len(teachers)} sample teachers")


def add_sample_students():
    """Add sample students to database"""
    with app.app_context():
        if Student.query.count() > 0:
            print("✓ Students already exist, skipping...")
            return
        
        students = [
            # Batch 2021-2025
            {'name': 'Arjun Singh', 'enrollment_id': 'ENG2021001', 'batch': '2021-2025', 'email': 'ENG2021001@university.com', 'phone': '9876543220'},
            {'name': 'Priya Sharma', 'enrollment_id': 'ENG2021002', 'batch': '2021-2025', 'email': 'ENG2021002@university.com', 'phone': '9876543221'},
            {'name': 'Rohan Verma', 'enrollment_id': 'ENG2021003', 'batch': '2021-2025', 'email': 'ENG2021003@university.com', 'phone': '9876543222'},
            {'name': 'Neha Gupta', 'enrollment_id': 'ENG2021004', 'batch': '2021-2025', 'email': 'ENG2021004@university.com', 'phone': '9876543223'},
            {'name': 'Vikas Kumar', 'enrollment_id': 'ENG2021005', 'batch': '2021-2025', 'email': 'ENG2021005@university.com', 'phone': '9876543224'},
            {'name': 'Deepa Singh', 'enrollment_id': 'ENG2021006', 'batch': '2021-2025', 'email': 'ENG2021006@university.com', 'phone': '9876543225'},
            
            # Batch 2022-2026
            {'name': 'Aditya Mishra', 'enrollment_id': 'ENG2022001', 'batch': '2022-2026', 'email': 'ENG2022001@university.com', 'phone': '9876543230'},
            {'name': 'Shreya Patel', 'enrollment_id': 'ENG2022002', 'batch': '2022-2026', 'email': 'ENG2022002@university.com', 'phone': '9876543231'},
            {'name': 'Harsh Verma', 'enrollment_id': 'ENG2022003', 'batch': '2022-2026', 'email': 'ENG2022003@university.com', 'phone': '9876543232'},
            {'name': 'Anjali Desai', 'enrollment_id': 'ENG2022004', 'batch': '2022-2026', 'email': 'ENG2022004@university.com', 'phone': '9876543233'},
            
            # Batch 2023-2027
            {'name': 'Rahul Solanki', 'enrollment_id': 'ENG2023001', 'batch': '2023-2027', 'email': 'ENG2023001@university.com', 'phone': '9876543240'},
            {'name': 'Divya Nair', 'enrollment_id': 'ENG2023002', 'batch': '2023-2027', 'email': 'ENG2023002@university.com', 'phone': '9876543241'},
            {'name': 'Karan Reddy', 'enrollment_id': 'ENG2023003', 'batch': '2023-2027', 'email': 'ENG2023003@university.com', 'phone': '9876543242'},
            {'name': 'Pooja Singh', 'enrollment_id': 'ENG2023004', 'batch': '2023-2027', 'email': 'ENG2023004@university.com', 'phone': '9876543243'}
        ]
        
        for student_data in students:
            student = Student(
                name=student_data['name'],
                enrollment_id=student_data['enrollment_id'],
                batch=student_data['batch'],
                email=student_data['email'],
                phone=student_data['phone']
            )
            # use enrollment ID as default password for simplicity
            student.set_password(student_data.get('password', student_data['enrollment_id']))
            db.session.add(student)
        
        db.session.commit()
        print(f"✓ Added {len(students)} sample students")


def add_sample_admin():
    """Add sample admin to database"""
    with app.app_context():
        if Admin.query.count() > 0:
            print("✓ Admin already exists, skipping...")
            return
        
        admin = Admin(
            name='System Administrator',
            email='admin@university.com',
            phone='9876543200'
        )
        admin.set_password('admin123')
        
        db.session.add(admin)
        db.session.commit()
        print("✓ Added sample admin")


def add_sample_subjects():
    """Add sample subjects to database"""
    with app.app_context():
        if Subject.query.count() > 0:
            print("✓ Subjects already exist, skipping...")
            return
        
        # Get teachers
        teachers = Teacher.query.all()
        
        if not teachers:
            print("✗ No teachers found, add teachers first")
            return
        
        subjects = [
            {'name': 'Data Structures', 'code': 'CS101', 'teacher_id': teachers[0].id, 'description': 'Fundamental concepts of data structures'},
            {'name': 'Web Development', 'code': 'CS201', 'teacher_id': teachers[0].id, 'description': 'Modern web development with HTML, CSS, JavaScript'},
            {'name': 'Database Management', 'code': 'CS301', 'teacher_id': teachers[0].id, 'description': 'Relational and NoSQL databases'},
            {'name': 'Digital Circuits', 'code': 'EC101', 'teacher_id': teachers[1].id, 'description': 'Digital logic and circuits design'},
            {'name': 'Electronics', 'code': 'EC201', 'teacher_id': teachers[1].id, 'description': 'Basic electronics and semiconductors'},
            {'name': 'Thermodynamics', 'code': 'ME101', 'teacher_id': teachers[2].id, 'description': 'Engineering thermodynamics and heat transfer'},
            {'name': 'Mechanics', 'code': 'ME201', 'teacher_id': teachers[2].id, 'description': 'Classical mechanics and system dynamics'}
        ]
        
        for subject_data in subjects:
            subject = Subject(
                name=subject_data['name'],
                code=subject_data['code'],
                teacher_id=subject_data['teacher_id'],
                description=subject_data.get('description', '')
            )
            db.session.add(subject)
        
        db.session.commit()
        print(f"✓ Added {len(subjects)} sample subjects")


def add_batch_configuration():
    """Add batch configuration"""
    with app.app_context():
        if BatchConfiguration.query.count() > 0:
            print("✓ Batch configuration already exists, skipping...")
            return
        
        batches = [
            {'batch_name': '2021-2025', 'start_year': 2021, 'end_year': 2025, 'total_students': 6},
            {'batch_name': '2022-2026', 'start_year': 2022, 'end_year': 2026, 'total_students': 4},
            {'batch_name': '2023-2027', 'start_year': 2023, 'end_year': 2027, 'total_students': 4}
        ]
        
        for batch_data in batches:
            batch = BatchConfiguration(
                batch_name=batch_data['batch_name'],
                start_year=batch_data['start_year'],
                end_year=batch_data['end_year'],
                total_students=batch_data['total_students']
            )
            db.session.add(batch)
        
        db.session.commit()
        print("✓ Added batch configuration")


def setup_all():
    """Run all setup functions"""
    print("\n" + "="*50)
    print("QR Attendance System - Database Setup")
    print("="*50 + "\n")
    
    init_database()
    add_sample_teachers()
    add_sample_students()
    add_sample_admin()
    add_sample_subjects()
    add_batch_configuration()
    
    print("\n" + "="*50)
    print("Setup completed successfully!")
    print("="*50)
    print("\nDefault Credentials:")
    print("-" * 40)
    print("Teacher Email: rajesh.kumar@university.com")
    print("Teacher Password: teacher123")
    print("Student Email: ENG2021001@university.com")
    print("Student Password: ENG2021001  (default is enrollment id)")
    print("Student ID: ENG2021001")
    print("Student Name: Arjun Singh")
    print("Batch: 2021-2025")
    print("Admin Email: admin@university.com")
    print("Admin Password: admin123")
    print("\nServer: http://localhost:5000")
    print("="*50 + "\n")


if __name__ == '__main__':
    setup_all()