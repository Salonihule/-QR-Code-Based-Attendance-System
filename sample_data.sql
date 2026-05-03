python setup.py-- ========================================
-- SAMPLE DATA FOR QR ATTENDANCE SYSTEM
-- Insert Sample Teachers, Students, Subjects
-- ========================================

-- ========== INSERT TEACHERS ==========
INSERT INTO teachers (name, email, password_hash, phone, department) VALUES
('Dr. Rajesh Kumar', 'rajesh.kumar@university.edu', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5YmMxSUZzJYDi', '9876543210', 'Computer Science'),
('Prof. Priya Singh', 'priya.singh@university.edu', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5YmMxSUZzJYDi', '9876543211', 'Electronics'),
('Dr. Amit Patel', 'amit.patel@university.edu', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5YmMxSUZzJYDi', '9876543212', 'Mechanical Engineering');

-- ========== INSERT STUDENTS (2021-2025 Batch) ==========
INSERT INTO students (name, enrollment_id, batch, email, phone) VALUES
('Arjun Singh', 'ENG2021001', '2021-2025', 'ENG2021001@university.com', '9876543220'),
('Priya Sharma', 'ENG2021002', '2021-2025', 'ENG2021002@university.com', '9876543221'),
('Rohan Verma', 'ENG2021003', '2021-2025', 'ENG2021003@university.com', '9876543222'),
('Neha Gupta', 'ENG2021004', '2021-2025', 'ENG2021004@university.com', '9876543223'),
('Vikas Kumar', 'ENG2021005', '2021-2025', 'ENG2021005@university.com', '9876543224'),
('Deepa Singh', 'ENG2021006', '2021-2025', 'ENG2021006@university.com', '9876543225');

-- ========== INSERT STUDENTS (2022-2026 Batch) ==========
INSERT INTO students (name, enrollment_id, batch, email, phone) VALUES
('Aditya Mishra', 'ENG2022001', '2022-2026', 'ENG2022001@university.com', '9876543230'),
('Shreya Patel', 'ENG2022002', '2022-2026', 'ENG2022002@university.com', '9876543231'),
('Harsh Verma', 'ENG2022003', '2022-2026', 'ENG2022003@university.com', '9876543232'),
('Anjali Desai', 'ENG2022004', '2022-2026', 'ENG2022004@university.com', '9876543233');

-- ========== INSERT STUDENTS (2023-2027 Batch) ==========
INSERT INTO students (name, enrollment_id, batch, email, phone) VALUES
('Rahul Solanki', 'ENG2023001', '2023-2027', 'ENG2023001@university.com', '9876543240'),
('Divya Nair', 'ENG2023002', '2023-2027', 'ENG2023002@university.com', '9876543241'),
('Karan Reddy', 'ENG2023003', '2023-2027', 'ENG2023003@university.com', '9876543242'),
('Pooja Singh', 'ENG2023004', '2023-2027', 'ENG2023004@university.com', '9876543243');

-- ========== INSERT ADMIN ==========
INSERT INTO admins (name, email, password_hash, phone) VALUES
('System Administrator', 'admin@university.edu', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5YmMxSUZzJYDi', '9876543200');

-- ========== INSERT SUBJECTS ==========
INSERT INTO subjects (name, code, teacher_id, description) VALUES
('Data Structures and Algorithms', 'CS101', 1, 'Fundamental concepts of data structures and algorithms'),
('Web Development', 'CS201', 1, 'Modern web development using HTML, CSS, JavaScript and Python'),
('Database Management Systems', 'CS301', 1, 'Relational and NoSQL databases design'),
('Digital Circuits and Logic Design', 'EC101', 2, 'Digital logic circuits and microprocessor basics'),
('Electronics and Semiconductors', 'EC201', 2, 'Discrete electronic components and amplifier circuits'),
('Thermodynamics and Heat Transfer', 'ME101', 3, 'Engineering thermodynamics principles'),
('Mechanics and Dynamics', 'ME201', 3, 'Classical mechanics and system dynamics');

-- ========== INSERT BATCH CONFIGURATION ==========
INSERT INTO batch_configuration (batch_name, start_year, end_year, total_students) VALUES
('2021-2025', 2021, 2025, 6),
('2022-2026', 2022, 2026, 4),
('2023-2027', 2023, 2027, 4);

-- ========== VIEW: Student Attendance Summary ==========
-- Run this query to get student attendance summary
-- SELECT 
--     s.id,
--     s.name,
--     s.enrollment_id,
--     s.batch,
--     subj.name as subject_name,
--     COUNT(CASE WHEN ar.status = 'present' THEN 1 END) as total_present,
--     COUNT(CASE WHEN ar.status = 'absent' THEN 1 END) as total_absent,
--     COUNT(CASE WHEN ar.status = 'late' THEN 1 END) as total_late,
--     COUNT(ar.id) as total_classes,
--     ROUND(COUNT(CASE WHEN ar.status = 'present' THEN 1 END) * 100.0 / COUNT(ar.id), 2) as attendance_percentage
-- FROM students s
-- LEFT JOIN attendance_records ar ON s.id = ar.student_id
-- LEFT JOIN subjects subj ON ar.subject_id = subj.id
-- GROUP BY s.id, subj.id
-- ORDER BY s.batch, s.name;

-- ========== VIEW: Class Attendance Report ==========
-- Run this query to get class-wise attendance
-- SELECT 
--     sess.session_date,
--     sess.class_time,
--     subj.name as subject_name,
--     t.name as teacher_name,
--     sess.batch,
--     sess.total_students,
--     sess.present_students,
--     sess.absent_students,
--     sess.late_students,
--     ROUND(sess.present_students * 100.0 / sess.total_students, 2) as attendance_percentage
-- FROM attendance_sessions sess
-- JOIN subjects subj ON sess.subject_id = subj.id
-- JOIN teachers t ON sess.teacher_id = t.id
-- WHERE sess.session_status = 'completed'
-- ORDER BY sess.session_date DESC;

-- ========== NOTES ==========
-- Password hashes are for 'teacher123' and 'admin123'
-- All tables are created with proper foreign keys and constraints
-- Indexes are optimized for quick queries
-- The system now only allows CLASSROOM attendance marking by teachers
-- Students CANNOT self-mark attendance
