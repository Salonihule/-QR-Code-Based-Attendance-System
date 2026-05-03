# QR Code Based Attendance System

This repository provides a **backend‑connected QR attendance application**. The frontend (`index.html`) communicates with a Python/Flask API that stores data in a local SQLite database. All logic, authentication and persistence are handled by the server; the browser simply displays the UI and calls the API.


## Quick Start

1. **Activate virtual environment** (if not already):
   ```powershell
   & ".\.venv\Scripts\Activate.ps1"
   ```
2. **Install Python dependencies** (one time):
   ```powershell
   pip install -r requirements.txt
   ```
3. **Initialize the database** (or reset):
   ```powershell
   rm -Force instance\attendance.db
   python setup.py
   ```
4. **Start the Flask backend** (keep this terminal open):
   ```powershell
   python app.py
   ```
   You should see "Running on http://0.0.0.0:5000".
5. **Serve the frontend over HTTP** (necessary for buttons, AJAX and camera access). In a new terminal run:
   ```powershell
   # simple Python web server, you can also use any static server
   python -m http.server 8000
   # then open in browser:
   start http://localhost:8000/index.html
   ```
   > ⚠️ Opening `index.html` directly with `file://` may prevent API calls and disable buttons.
6. When the page loads check the header says **Backend Connected • Ready to use**.

### Default Credentials

- **Teacher:** rajesh.kumar@university.com / teacher123
- **Student:** ENG2021001@university.com / ENG2021001
- **Admin:** admin@university.com / admin123

### Basic Workflow

- **Teachers** log in, start an attendance session, mark or bulk-mark students, and end the session to view totals.
- **Students** log in with their email/password and view their own attendance records.
- **Admins** can add students/subjects and view all attendance reports.

## Project Structure

```
qr-attendance-system/
├── index.html              # Frontend UI
├── static/
│   ├── css/styles.css      # Extracted styles
│   └── js/app.js           # Frontend logic (combined)
├── app.py                  # Flask server with REST API
├── models.py               # ORM models
├── auth.py                 # Authentication helpers
├── attendance.py           # Attendance business logic
├── qr_handler.py           # QR generation/decoding
├── setup.py                # Sample data loader
├── requirements.txt        # Python libs
├── instance/               # SQLite database location
└── README.md               # This documentation
```

## Cleaning Up

Removed obsolete files (`offline.html`, `login.json`, `api.js`) and consolidated styles/scripts for clarity.

---

Feel free to edit templates, expand the API, or add new features as needed.

## Browser Compatibility 🌐

| Browser | QR Scan | QR Gen | Storage |
|---------|---------|--------|---------|
| Chrome | ✅ | ✅ | ✅ |
| Firefox | ✅ | ✅ | ✅ |
| Safari | ✅ | ✅ | ✅ |
| Edge | ✅ | ✅ | ✅ |

**Camera access required for QR scanning** (you'll be prompted for permission)

## Data Format 📊

### Lecture Record
```json
{
  "id": "LEX01234567",
  "teacherId": "teacher@university.edu",
  "subject": "Data Structures",
  "topic": "Trees & Graphs",
  "date": "2026-02-23",
  "time": "10:00",
  "qrToken": "LEX01234567|ABC123XYZ",
  "createdDate": "2/23/2026, 10:30:45 AM"
}
```

### Student Record
```json
{
  "id": "ENG2021001",
  "name": "John Doe",
  "dept": "Computer Engineering",
  "createdDate": "2/23/2026"
}
```

### Attendance Record
```json
{
  "studentId": "ENG2021001",
  "studentName": "John Doe",
  "lectureId": "LEX01234567",
  "subject": "Data Structures",
  "topic": "Trees & Graphs",
  "date": "2026-02-23",
  "timestamp": "10:35:20 AM",
  "scannedAt": "2/23/2026, 10:35:45 AM"
}
```

## Quick Tips 💡

1. **Multiple teachers?** Each teacher can login with their own credentials (tracked in records)
2. **Sync across devices?** Export CSV, then import data via localStorage
3. **Reset everything?** Clear browser's LocalStorage for the site
4. **Print QR codes?** Use the Print button to create hard copies for ID cards
5. **Large classes?** Camera scanner is faster than manual marking

## Keyboard Shortcuts ⌨️

- Use `Tab` to navigate between form fields
- Press `Enter` to submit forms
- Camera prompt appears automatically on scanner start

## Known Limitations 🚫

- Data is local to this browser (not cloud-synced)
- QR token is unique but based on current timestamp
- No role-based permissions (all logged-in users are admins)
- No digital signature/verification of scans

## Future Enhancements 🔮

Possible additions for production use:
- Cloud database integration (Firebase, Supabase)
- User role management (admin, teacher, student)
- QR code watermark with school logo
- Attendance analytics & reports
- Late/absent status tracking
- Parent notifications
- Export to Excel with formatting
- API endpoint for external integration

## Troubleshooting 🔧

| Issue | Solution |
|-------|----------|
| Camera not working | Grant camera permission in browser settings |
| QR not scanning | Ensure good lighting, hold steady, clean phone camera |
| Data disappeared | Check localStorage isn't cleared (F12 → Application → LocalStorage) |
| Can't login | Try different role (teacher/student) first |
| Buttons not working or page seems dead | Make sure you're accessing via `http://` (use `python -m http.server` in project root) rather than `file://` |
| Scanner stuck | Click Stop Scanner, refresh page, try again |

## Reset/Clear Data

To clear all data and start fresh:
1. Open browser DevTools (`F12`)
2. Go to **Application** → **LocalStorage**
3. Find `qr_attendance_db_v1` and delete it
4. Refresh page

## Security Notes 🔒

**This is a demo system.** For production use:
- Add user authentication (backend server)
- Use secure token generation
- Implement database (not LocalStorage)
- Add digital signatures to QR codes
- Implement role-based access control
- Add audit logging

## License

Free to use for educational purposes. Modify as needed!

---

**Perfect for Engineering Colleges! 🎓✅**
- Computer Engineering
- Mechanical Engineering  
- Electrical Engineering
- Civil Engineering
- And more...
