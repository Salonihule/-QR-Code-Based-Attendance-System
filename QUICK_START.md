# QUICK START GUIDE - QR Code Attendance System

## 🚀 GET STARTED IN 5 MINUTES

### Step 1: Install Dependencies (1 minute)
Open Command Prompt and run:
```bash
cd "c:\QR code based attendance system"
pip install -r requirements.txt
```

### Step 2: Initialize Database (30 seconds)
```bash
python setup.py
```

You'll see:
```
========================================
QR Attendance System - Database Setup
========================================

✓ Database tables created successfully
✓ Added 3 sample teachers
✓ Added 6 sample students
✓ Added 1 sample admin
✓ Added 5 sample subjects

Setup completed successfully!
```

### Step 3: Start Python Backend (30 seconds)
```bash
python app.py
```

You should see:
```
 * Running on http://0.0.0.0:5000
 * Debug mode: on
```

**Keep this terminal window open while using the system.**

### Step 4: Serve the Frontend (30 seconds)
> ⚠️ You **must** load the page over HTTP. Opening `index.html` directly with `file://` will block API requests and disable buttons.

Start a simple web server in a new terminal:
```powershell
cd "c:\QR code based attendance system"
python -m http.server 8000
```
Then open the URL in your browser:
```
http://localhost:8000/index.html
```
(This also enables camera access for QR scanning.)

### ✅ YOU'RE DONE! 

The system is now running. You can try logging in with the default credentials below.

---

## 👤 LOGIN CREDENTIALS

### Teacher
```
Email: rajesh.kumar@university.com
Password: teacher123
```

### Student
```
Email: ENG2021001@university.com
Password: ENG2021001
```
*Email must end with .com.*

*Note: students now log in using email and password.*

### Admin
```
Email: admin@university.com
Password: admin123
```

---

## 📋 FEATURES TO TRY

### 1. **Teacher Features**
- Login as teacher
- View subjects assigned to you
- Generate QR code for attendance
- Students scan your QR code
- View attendance reports

### 2. **Student Features**
- Login with enrollment ID
- Scan teacher's QR code to mark attendance
- View your attendance records
- Check attendance percentage

### 3. **Admin Features**
- Add new students
- Create new subjects
- View all attendance records
- Generate system reports

---

## 🎥 TYPICAL WORKFLOW

### 1. Teacher Initiates Attendance
```
1. Teacher logs in → rajesh.kumar@university.com
2. Teacher selects a subject → "Data Structures"
3. Generate QR Code button clicked
4. Large QR code displayed
```

### 2. Student Marks Attendance
```
1. Student logs in → ENG2021001 / Arjun Singh
2. Student clicks "Scan QR Code"
3. Camera opens
4. Student points at teacher's QR code
5. System says "✓ Attendance Marked Successfully"
```

### 3. Check Reports
```
1. Go to Reports section
2. Select student and subject
3. View attendance percentage
4. Download attendance history
```

---

## 🔧 TROUBLESHOOTING

### Problem 1: "Connection refused" error in browser
**Solution:**
- Make sure Python server is running (Step 3)
- Check if terminal shows "Running on http://0.0.0.0:5000"
- Try refreshing the page (F5)

### Problem 2: "Database is locked"
**Solution:**
- Close all browser windows
- Stop Python server (Ctrl+C)
- Delete `attendance.db` file
- Run `python setup.py` again
- Run `python app.py` again

### Problem 3: "ModuleNotFoundError" on setup
**Solution:**
```bash
# Make sure you're in the correct directory
cd "c:\QR code based attendance system"

# Reinstall all packages
pip install --upgrade pip
pip install -r requirements.txt
```

### Problem 4: Webcam not working
**Check:**
1. Does your computer have a webcam?
2. Is another app using the camera?
3. Have you given browser permission to use camera?
4. In browser settings, allow camera access

---

## 📱 API ENDPOINTS (For Advanced Users)

### Check Server Health
```
GET http://localhost:5000/api/health
```

### Teacher Login
```
POST http://localhost:5000/api/login/teacher
Body: { "email": "rajesh.kumar@university.edu", "password": "teacher123" }
```

### Student Login
```
POST http://localhost:5000/api/login/student
Body: { "email": "ENG2021001@university.com", "password": "ENG2021001" }
```

### Mark Attendance
```
POST http://localhost:5000/api/attendance/mark
Body: { "student_id": 1, "subject_id": 1, "qr_data": "scanned_data" }
```

### Get Attendance Report
```
GET http://localhost:5000/api/attendance/report?student_id=1
```

---

## 📁 FILES CREATED

```
c:\QR code based attendance system\
├── index.html              ← Frontend (open this in browser)
├── api.js                  ← API communication helpers
├── app.py                  ← Main Python backend
├── models.py               ← Database models
├── auth.py                 ← Authentication logic
├── qr_handler.py          ← QR code functions
├── attendance.py          ← Attendance logic
├── setup.py               ← Database setup
├── requirements.txt       ← Python libraries
├── .env                   ← Configuration
├── attendance.db          ← Database (auto-created)
├── SETUP_GUIDE.md         ← Detailed setup manual
└── README.md              ← Project information
```

---

## ⚡ WHAT EACH PYTHON FILE DOES

### app.py
- Main Flask web server
- Handles all API requests from the browser
- Creates endpoints like `/api/login/teacher`, `/api/attendance/mark`, etc.

### models.py
- Defines database tables (Teacher, Student, Admin, Subject, AttendanceRecord)
- Uses SQLAlchemy ORM

### auth.py
- Handles login authentication
- Creates secure tokens (JWT)
- Verifies passwords with bcrypt

### qr_handler.py
- Generates QR codes (for students/attendance)
- Decodes scanned QR codes
- Handles webcam input

### attendance.py
- Marks attendance in database
- Generates attendance reports
- Calculates attendance percentage

### setup.py
- Initializes database tables
- Adds sample data (teachers, students, subjects)

---

## 🛠️ CUSTOMIZATION

### Add More Students
Edit `setup.py`:
```python
students = [
    {
        'name': 'Your Name Here',
        'enrollment_id': 'ENG2024001',
        'batch': '2024-2028',
        'email': 'youremail@student.edu',
        'phone': '9876543210'
    },
    # Add more students here
]
```

Then run:
```bash
python setup.py
```

### Change Default Password
Edit `.env` file:
```
SECRET_KEY=change-this-to-a-random-string
```

### Change Port Number
Edit `app.py` at the bottom:
```python
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8080)  # Change 5000 to 8080
```

Then update HTML to use new port:
```javascript
const API_BASE_URL = 'http://localhost:8080/api';
```

---

## 📊 SYSTEM REQUIREMENTS

- **OS**: Windows, Mac, or Linux
- **Python**: 3.8+
- **RAM**: 512 MB minimum
- **Storage**: 100 MB (database grows over time)
- **Browser**: Chrome, Firefox, Edge (any modern browser)
- **Webcam**: Required for QR scanning (optional if using screenshots)

---

## ❓ FREQUENTLY ASKED QUESTIONS

**Q: Can I run this on my phone?**
A: No, Python needs a computer. But you can access the browser interface from any device on the same network.

**Q: How do I backup my data?**
A: Copy the `attendance.db` file to another location.

**Q: Can I use a different database?**
A: Yes! Change line in `app.py`:
```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///attendance.db'
# To:
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://user:pass@localhost/attendance'
```

**Q: How many students can the system handle?**
A: Thousands! SQLite is fine for up to 100,000 records. For more, use PostgreSQL.

**Q: Is this production-ready?**
A: It's ready for small institutions. For large-scale deployment, use PostgreSQL and a proper hosting service.

---

## 🎓 LEARNING PATH

1. **Week 1**: Get system running, explore features
2. **Week 2**: Customize students/subjects, modify colors
3. **Week 3**: Add email notifications in `app.py`
4. **Week 4**: Deploy to cloud (AWS/Azure/Heroku)

---

## 🎉 YOU'RE READY!

Everything is set up. Click on `index.html` and enjoy your QR-based attendance system!

---

## 💡 NEXT STEPS

1. Test with sample data
2. Add your actual students
3. Deploy to a server
4. Train teachers and students
5. Monitor and improve

---

**Need Help?**
- Check the detailed SETUP_GUIDE.md
- Review the API endpoints documentation
- Look at api.js for examples of API calls

**Happy Scanning! 📱✓**
