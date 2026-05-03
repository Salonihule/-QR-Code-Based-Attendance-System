"""
Attendance Tracking Module - CLASSROOM ONLY
Teachers mark attendance for students in classroom
"""

from datetime import datetime, date
from models import AttendanceRecord, Student, Subject, AttendanceSession, Teacher
from models import db


# ==================== MARK ATTENDANCE (TEACHER ONLY) ====================

def mark_attendance_by_teacher(student_id, subject_id, teacher_id, status='present', 
                                notes='', classroom_location='', qr_code_id=None):
    """
    Mark attendance for a student in classroom by teacher
    Args:
        student_id (int): Student ID
        subject_id (int): Subject ID
        teacher_id (int): Teacher ID (who is marking)
        status (str): Attendance status (present, absent, late, leave)
        notes (str): Additional notes
        classroom_location (str): Where attendance was taken
        qr_code_id (int): Reference QR code ID
    Returns:
        dict: Result with success status and message
    """
    try:
        # Verify student and subject exist
        student = Student.query.get(student_id)
        subject = Subject.query.get(subject_id)
        teacher = Teacher.query.get(teacher_id)
        
        if not student:
            return {'success': False, 'message': 'Student not found'}
        
        if not subject:
            return {'success': False, 'message': 'Subject not found'}
        
        if not teacher:
            return {'success': False, 'message': 'Teacher not found'}
        
        # Check if attendance already marked today
        today = date.today()
        existing = AttendanceRecord.query.filter_by(
            student_id=student_id,
            subject_id=subject_id,
            attendance_date=today
        ).first()
        
        if existing:
            return {
                'success': False,
                'message': 'Attendance already marked for this student today',
                'already_present': True
            }
        
        # Create attendance record
        attendance = AttendanceRecord(
            student_id=student_id,
            subject_id=subject_id,
            teacher_id=teacher_id,
            attendance_date=today,
            status=status,
            marked_by_teacher=teacher.name,
            batch=student.batch,
            classroom_location=classroom_location,
            notes=notes,
            qr_code_id=qr_code_id
        )
        
        db.session.add(attendance)
        db.session.commit()
        
        return {
            'success': True,
            'message': f'Attendance marked as {status}',
            'attendance_id': attendance.id,
            'student_name': student.name,
            'subject_name': subject.name,
            'status': status,
            'timestamp': attendance.marked_at.isoformat() if attendance.marked_at else None
        }
    
    except Exception as e:
        db.session.rollback()
        return {'success': False, 'message': f'Error marking attendance: {str(e)}'}


def bulk_mark_attendance(attendance_list, subject_id, teacher_id, classroom_location=''):
    """
    Mark attendance for multiple students at once (bulk operation)
    Args:
        attendance_list (list): List of {'student_id': int, 'status': str, 'notes': str}
        subject_id (int): Subject ID
        teacher_id (int): Teacher ID
        classroom_location (str): Classroom location
    Returns:
        dict: Result with count of marked and failed
    """
    try:
        marked_count = 0
        failed_count = 0
        results = []
        
        for item in attendance_list:
            student_id = item.get('student_id')
            status = item.get('status', 'present')
            notes = item.get('notes', '')
            
            result = mark_attendance_by_teacher(
                student_id=student_id,
                subject_id=subject_id,
                teacher_id=teacher_id,
                status=status,
                notes=notes,
                classroom_location=classroom_location
            )
            
            if result['success']:
                marked_count += 1
            else:
                failed_count += 1
            
            results.append(result)
        
        return {
            'success': True,
            'marked_count': marked_count,
            'failed_count': failed_count,
            'message': f'Marked {marked_count} students, {failed_count} failed',
            'results': results
        }
    
    except Exception as e:
        return {'success': False, 'message': f'Error in bulk marking: {str(e)}'}


# ==================== GET ATTENDANCE REPORT ====================

def get_attendance_report(student_id=None, subject_id=None, teacher_id=None, batch=None):
    """
    Get attendance report based on filters
    Args:
        student_id (int): Filter by student ID
        subject_id (int): Filter by subject ID
        teacher_id (int): Filter by teacher ID
        batch (str): Filter by batch
    Returns:
        list: Attendance records
    """
    try:
        query = AttendanceRecord.query
        
        if student_id:
            query = query.filter_by(student_id=student_id)
        
        if subject_id:
            query = query.filter_by(subject_id=subject_id)
        
        if teacher_id:
            query = query.filter_by(teacher_id=teacher_id)
        
        if batch:
            query = query.filter_by(batch=batch)
        
        records = query.order_by(AttendanceRecord.attendance_date.desc(), 
                                 AttendanceRecord.marked_at.desc()).all()
        
        report = [{
            'id': r.id,
            'student_id': r.student_id,
            'student_name': r.student.name if r.student else None,
            'enrollment_id': r.student.enrollment_id if r.student else None,
            'subject_id': r.subject_id,
            'subject_name': r.subject.name if r.subject else None,
            'date': r.attendance_date.isoformat() if r.attendance_date else None,
            'status': r.status,
            'marked_by': r.marked_by_teacher,
            'classroom': r.classroom_location,
            'notes': r.notes,
            'marked_at': r.marked_at.isoformat() if r.marked_at else None
        } for r in records]
        
        return report
    
    except Exception as e:
        raise Exception(f"Error retrieving attendance report: {str(e)}")


def get_student_attendance(student_id, subject_id=None):
    """
    Get attendance percentage for a student
    Args:
        student_id (int): Student ID
        subject_id (int): Optional subject filter
    Returns:
        dict: Attendance statistics
    """
    try:
        query = AttendanceRecord.query.filter_by(student_id=student_id)
        
        if subject_id:
            query = query.filter_by(subject_id=subject_id)
        
        records = query.all()
        student = Student.query.get(student_id)
        
        if not records:
            return {
                'student_id': student_id,
                'student_name': student.name if student else 'Unknown',
                'total_classes': 0,
                'present': 0,
                'absent': 0,
                'late': 0,
                'leave': 0,
                'attendance_percentage': 0.0
            }
        
        total = len(records)
        present = len([r for r in records if r.status == 'present'])
        absent = len([r for r in records if r.status == 'absent'])
        late = len([r for r in records if r.status == 'late'])
        leave = len([r for r in records if r.status == 'leave'])
        
        percentage = (present / total * 100) if total > 0 else 0
        
        return {
            'student_id': student_id,
            'student_name': records[0].student.name if records[0].student else 'Unknown',
            'total_classes': total,
            'present': present,
            'absent': absent,
            'late': late,
            'leave': leave,
            'attendance_percentage': round(percentage, 2),
            'attendance_details': get_attendance_report(student_id=student_id, subject_id=subject_id)
        }
    
    except Exception as e:
        raise Exception(f"Error calculating attendance: {str(e)}")


def get_class_attendance(subject_id, batch=None):
    """
    Get attendance statistics for entire class
    Args:
        subject_id (int): Subject ID
        batch (str): Optional batch filter
    Returns:
        dict: Class attendance statistics
    """
    try:
        query = AttendanceRecord.query.filter_by(subject_id=subject_id)
        
        if batch:
            query = query.filter_by(batch=batch)
        
        records = query.all()
        
        if not records:
            return {
                'subject_id': subject_id,
                'total_records': 0,
                'student_attendance': []
            }
        
        # Group by student
        student_stats = {}
        for record in records:
            if record.student_id not in student_stats:
                student_stats[record.student_id] = {
                    'student_id': record.student_id,
                    'student_name': record.student.name if record.student else 'Unknown',
                    'enrollment_id': record.student.enrollment_id if record.student else None,
                    'total': 0,
                    'present': 0,
                    'absent': 0,
                    'late': 0,
                    'leave': 0
                }
            
            student_stats[record.student_id]['total'] += 1
            student_stats[record.student_id][record.status] += 1
        
        # Calculate percentages
        for stats in student_stats.values():
            total = stats['total']
            stats['attendance_percentage'] = round((stats['present'] / total * 100), 2) if total > 0 else 0
        
        return {
            'subject_id': subject_id,
            'total_records': len(records),
            'student_attendance': sorted(list(student_stats.values()), key=lambda x: x['student_name'])
        }
    
    except Exception as e:
        raise Exception(f"Error calculating class attendance: {str(e)}")


def get_session_attendance(session_id):
    """
    Get detailed attendance for a specific session
    Args:
        session_id (int): Attendance session ID
    Returns:
        dict: Session details with attendance records
    """
    try:
        session = AttendanceSession.query.get(session_id)
        if not session:
            raise Exception('Session not found')
        
        records = AttendanceRecord.query.filter_by(
            subject_id=session.subject_id,
            attendance_date=session.session_date
        ).all()
        
        attendance_data = [{
            'student_id': r.student_id,
            'student_name': r.student.name if r.student else 'Unknown',
            'enrollment_id': r.student.enrollment_id if r.student else None,
            'status': r.status,
            'marked_at': r.marked_at.isoformat() if r.marked_at else None
        } for r in records]
        
        return {
            'session_id': session.id,
            'date': session.session_date.isoformat() if session.session_date else None,
            'time': session.class_time,
            'subject_name': session.subject.name if session.subject else None,
            'teacher_name': session.teacher_obj.name if session.teacher_obj else None,
            'batch': session.batch,
            'classroom': session.classroom_location,
            'total_students': session.total_students,
            'present': session.present_students,
            'absent': session.absent_students,
            'late': session.late_students,
            'attendance_records': attendance_data
        }
    
    except Exception as e:
        raise Exception(f"Error getting session attendance: {str(e)}")