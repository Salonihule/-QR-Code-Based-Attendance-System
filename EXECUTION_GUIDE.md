# HOW TO RUN THE SYSTEM - STEP BY STEP

## 🎯 CLASSROOM ATTENDANCE SYSTEM - Execution Guide

**Remember:** This is a CLASSROOM-ONLY system where teachers mark attendance, not students!

---

## 📍 WHERE TO RUN WHAT

### Terminal 1️⃣ - Install Dependencies
```
Location: Command Prompt / PowerShell
Folder: c:\QR code based attendance system
```

```bash
cd "c:\QR code based attendance system"
pip install -r requirements.txt
```

⏱️ **Takes 2-3 minutes**

Expected output:
```
Installing collected packages: Flask, SQLAlchemy, qrcode, ...
Successfully installed Flask-2.3.3 ...
```

---

### Terminal 2️⃣ - Initialize Database
```
Location: Command Prompt / PowerShell (SAME or NEW)
Folder: c:\QR code based attendance system
```

```bash
python setup.py
```

⏱️ **Takes 10 seconds**

Expected output:
```
========================================
QR Attendance System - Database Setup
========================================

✓ Database tables created successfully
✓ Added 3 sample teachers
✓ Added 14 sample students
✓ Added 1 sample admin
✓ Added 7 sample subjects

Setup completed successfully!

Default Credentials:
─────────────────────────────
Teacher Email: rajesh.kumar@university.com
Teacher Password: teacher123
...
```

**This creates:**
- `attendance.db` file in the folder

---

### Terminal 3️⃣ - Start Backend Server ⭐ IMPORTANT
```
Location: Command Prompt / PowerShell (NEW and SEPARATE)
Folder: c:\QR code based attendance system
```

```bash
python app.py
```

⏱️ **Runs forever (until you stop it)**

Expected output:
```
 * Debug mode: on
 * Running on http://0.0.0.0:5000
 * Press CTRL to quit
```

✅ **KEEP THIS TERMINAL OPEN!** 
- Do NOT close this window
- This is your backend server
- If you close it, website won't work

---

### Terminal 4️⃣ (or File Explorer) - Open Website
```
Location: Command Prompt / PowerShell (NEW)
Folder: c:\QR code based attendance system
```

**Option A - Command (Recommended):**
```bash
start index.html
```

**Option B - Manual:**
1. Open File Explorer
2. Go to `c:\QR code based attendance system`
3. Double-click `index.html`
4. Website opens in browser

✅ **Website is now running!**

---

## 📊 YOUR SCREEN SHOULD LOOK LIKE THIS

### During Setup:
```
Terminal 1 (Closed after install)
Terminal 2 (Closed after setup)
Terminal 3 (STILL RUNNING) ← DO NOT CLOSE
    ✓ Running on http://0.0.0.0:5000
Browser Tab
    ✓ http://0.0.0.0:5000/
```

---

## 🔑 LOGIN & TEST

### **Teacher Login:**

1. Browser opens with login page
2. Select "Teacher" role
3. Enter:
   - Email: `rajesh.kumar@university.com`
   - Password: `teacher123`
4. Click "Teacher Login"

✅ You should see Teacher Dashboard

### **Student Login:**

1. Click "Student" role
2. Enter:
   - Email: `ENG2021001@university.com`
   - Password: `ENG2021001`
3. Click "Student Login"

*Note: student login now uses email and password.*

✅ You should see Student Dashboard (VIEW ONLY - no attendance marking)

---

## 🎓 TEST THE WORKFLOW

### **1. Teacher Takes Attendance:**

```
As Teacher:
1. Login with teacher credentials
2. Select subject (e.g., "Data Structures")
3. Select batch (e.g., "2021-2025")
4. Click "Start Attendance Session"
   ↓
5. See list of 6 students from that batch
6. Click "Mark Present" for each student
   OR
7. Click "Bulk Mark All Present"
   ↓
8. Click "End Session"
9. See statistics (6 present, 0 absent, etc.)
```

### **2. Student Views Attendance:**

```
As Student (ENG2021001 - Arjun Singh):
1. Login with student credentials
2. You should see in your dashboard:
   - Name: Arjun Singh
   - Enrollment: ENG2021001
   - Batch: 2021-2025
3. Click "View Attendance"
4. See all your attendance records
5. See percentage (100% if just marked)
```

### **3. Admin Manages Data:**

```
As Admin:
1. Login with admin credentials
2. Add new students
3. Add new subjects
4. View all attendance records
5. Generate reports
```

---

## 🔄 DAILY USAGE FLOW

### **Morning (Before Class):**

```
Step 1: Start Backend Server
Terminal> python app.py
   ✓ Wait for "Running on http://0.0.0.0:5000"

Step 2: Open Website
Terminal> start index.html
   ✓ Browser opens automatically

Step 3: Teacher Login
   - Email: rajesh.kumar@university.com
   - Password: teacher123
```

### **During Class:**

```
Step 1: "Start Attendance Session"
   - Subject: Data Structures
   - Batch: 2021-2025
   - Time: 10:00 AM
   - Room: Room 101

Step 2: Mark Attendance
   - Arjun Singh → Present ✓
   - Priya Sharma → Absent ✗
   - Rohan Verma → Late 🕐
   - Neha Gupta → Present ✓
   - Vikas Kumar → Leave 📄
   - Deepa Singh → Present ✓

Step 3: "End Session"
   - Statistics show: 3 Present, 1 Absent, 1 Late, 1 Leave
```

### **After Class:**

```
Step 1: Check Reports
   - View attendance percentage
   - See absentee list

Step 2: Close System
   - Close browser tab
   - Can keep server running for next class
   - OR press Ctrl+C in Terminal 3 to stop server
```

---

## 🛑 HOW TO STOP THE SYSTEM

### **Option 1: Stop Server Only**
```
Terminal 3 (where app.py is running):
Press: Ctrl + C

Output:
^C
KeyboardInterrupt
 * App stopped
```

Website will stop working, but database is safe.

### **Option 2: Stop Everything**
```
Close all terminals and browser
- Terminal 1: Already closed
- Terminal 2: Already closed  
- Terminal 3: Close now (press Ctrl+C)
- Terminal 4: Not really a terminal
- Browser: Close tab
```

Database stays! Just run `python app.py` next time to restart.

---

## 📂 FILE STRUCTURE AFTER SETUP

```
c:\QR code based attendance system\
├── index.html                 ← Open this in browser
├── api.js                     ← Frontend API code
├── app.py                     ← Run: python app.py
├── models.py                  ← Database structure
├── auth.py                    ← Login logic
├── qr_handler.py             ← QR code functions
├── attendance.py             ← Attendance functions
├── setup.py                  ← Run: python setup.py
├── attendance.db             ← Database (CREATED by setup.py)
├── requirements.txt          ← Libraries to install
├── .env                      ← Configuration
├── database_schema.sql       ← SQL table creation queries
├── sample_data.sql           ← SQL sample data
├── SQL_QUERIES_GUIDE.md      ← All SQL queries explained
├── SETUP_GUIDE.md            ← Detailed setup
├── QUICK_START.md            ← Quick start (5 min)
└── README.md                 ← Project info
```

---

## ✅ CHECKLIST BEFORE RUNNING

- [ ] Python installed (python --version)
- [ ] In correct folder: c:\QR code based attendance system
- [ ] All files present (check with: dir)
- [ ] Run: pip install -r requirements.txt
- [ ] Run: python setup.py
- [ ] Run: python app.py (in new terminal)
- [ ] Open: index.html in browser
- [ ] See login page ✓
- [ ] Login works ✓
- [ ] Can mark attendance ✓

---

## 🆘 TROUBLESHOOTING

### **"Connection refused" in browser**
```
Solution:
1. Check Terminal 3 - is app.py still running?
2. If not, run: python app.py
3. Wait for "Running on http://0.0.0.0:5000"
4. Refresh browser (F5)
```

### **"ModuleNotFoundError: No module named 'flask'"**
```
Solution:
cd "c:\QR code based attendance system"
pip install -r requirements.txt
(Run this again to make sure all packages installed)
```

### **"Database is locked"**
```
Solution:
1. Press Ctrl+C in Terminal 3 to stop app.py
2. Delete file: attendance.db
3. Run: python setup.py
4. Run: python app.py
```

### **Port 5000 already in use**
```
Solution:
Edit app.py, last line, change 5000 to 8080:
app.run(debug=True, host='0.0.0.0', port=8080)

Also update index.html first lines:
const API_BASE_URL = 'http://localhost:8080/api';
```

### **Browser shows blank page**
```
Solution:
1. Check console (F12): Are there errors?
2. Check Terminal 3: Any error messages?
3. Refresh browser (Ctrl+Shift+R - hard refresh)
4. Try different browser (Chrome, Firefox, Edge)
```

---

## 📞 QUICK REFERENCE

| Task | Command | Terminal | Time |
|------|---------|----------|------|
| Install | `pip install -r requirements.txt` | New | 2-3 min |
| Setup DB | `python setup.py` | New | 10 sec |
| Start Server | `python app.py` | New | Runtime |
| Open Site | `start index.html` | New | Runtime |
| Stop Server | `Ctrl+C` | Terminal 3 | - |
| Run Query | `sqlite3 attendance.db` | New | Anytime |

---

## 🎉 YOU'RE READY!

```
1. Open terminal
2. cd "c:\QR code based attendance system"
3. pip install -r requirements.txt
4. python setup.py
5. python app.py         ← Keep this running in separate terminal
6. start index.html
7. Login as teacher
8. Mark attendance & Done!
```

**System is now LIVE! 🚀**

Teacher marks attendance, Students view only, Admin manages!

---

## 📈 AFTER FIRST RUN

### **To use system again next day:**
```
Just run these 2 commands:
1. python app.py
2. start index.html

All data is saved in attendance.db!
```

### **To add more students:**
Edit setup.py, modify students list, run: python setup.py

### **To change teachers/subjects:**
Edit sample_data.sql, then modify setup.py

---

**Questions? Check:**
- SQL_QUERIES_GUIDE.md - Database queries
- SETUP_GUIDE.md - Detailed setup
- QUICK_START.md - 5-minute version
- api.js - API documentation
