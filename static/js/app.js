// Combined JavaScript for the QR attendance frontend
// originally inlined in index.html

// API Configuration
// use current hostname in case localhost isn't resolving
const API_BASE = `http://${window.location.hostname}:5000/api`;
let currentUser = null;
let currentSession = null;

// ==================== UTILITY FUNCTIONS ====================
function showMessage(msg, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type}`;
    alertDiv.innerHTML = `<i class="fas fa-info-circle"></i> ${msg}`;
    
    const content = document.querySelector('.content');
    if (content.firstChild === content.querySelector('.page.active')) {
        content.insertBefore(alertDiv, content.querySelector('.page.active'));
    } else {
        content.insertBefore(alertDiv, content.querySelector('.page.active').nextSibling);
    }
    
    setTimeout(() => alertDiv.remove(), 5000);
}

function switchPage(pageId) {
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    document.getElementById(pageId).classList.add('active');
}

function switchTab(event, tabId) {
    document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.getElementById(tabId).classList.add('active');
    event.target.classList.add('active');
}

// === server health monitoring ===
async function checkServer() {
    try {
        const resp = await fetch(API_BASE + '/health');
        if (resp.ok) {
            document.getElementById('headerStatus').innerText = 'Backend Connected • Ready to use';
            return true;
        }
    } catch (e) {
        // fall through
    }
    document.getElementById('headerStatus').innerText = '⚠️ Backend NOT reachable';
    return false;
}

// run health check on load and every 5 seconds
window.addEventListener('load', () => {
    checkServer();
    setInterval(checkServer, 5000);
});

async function apiCall(endpoint, method = 'GET', body = null) {
    try {
        const options = {
            method,
            headers: { 'Content-Type': 'application/json' }
        };
        
        if (currentUser?.token) {
            options.headers['Authorization'] = `Bearer ${currentUser.token}`;
        }
        
        if (body) options.body = JSON.stringify(body);
        
        const response = await fetch(API_BASE + endpoint, options);
        
        if (!response.ok) {
            const error = await response.json().catch(() => ({}));
            throw new Error(error.message || `Error: ${response.status}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('API Error:', error);
        showMessage(error.message || 'Network error', 'danger');
        throw error;
    }
}

function selectRole(role, evt) {
    // evt is the click event used to mark the button active
    document.querySelectorAll('.role-btn').forEach(b => b.classList.remove('active'));
    if (evt && evt.currentTarget) evt.currentTarget.classList.add('active');
    
    document.getElementById('teacherLogin').style.display = role === 'teacher' ? 'block' : 'none';
    document.getElementById('studentLogin').style.display = role === 'student' ? 'block' : 'none';
    document.getElementById('adminLogin').style.display = role === 'admin' ? 'block' : 'none';
} 

// ==================== AUTHENTICATION ====================
async function loginTeacher() {
    console.log('loginTeacher clicked');
    const btn = document.getElementById('btnLoginTeacher');
    btn.disabled = true;

    const email = document.getElementById('teacherEmail').value.trim();
    const password = document.getElementById('teacherPassword').value.trim();
    
    if (!email || !password) { btn.disabled = false; return showMessage('Please fill all fields', 'danger'); }
    if (!email.toLowerCase().endsWith('.com')) { btn.disabled = false; return showMessage('Email must end with .com', 'danger'); }

    // ensure backend reachable before attempting login
    const up = await checkServer();
    if (!up) { btn.disabled = false; return showMessage('Backend not connected', 'danger'); }

    try {
        const response = await apiCall('/login/teacher', 'POST', { email, password });
        currentUser = { ...response, type: 'teacher' };
        document.getElementById('headerStatus').innerHTML = `👨‍🏫 ${email} ${currentUser.teacher_id ? '<span class="success-badge">✓ Connected</span>' : ''}`;

        // Load subjects
        const subjResp = await apiCall('/subjects');
        const subjects = subjResp.subjects || [];
        const html = '<option value="">Select subject...</option>' + 
                     subjects.map(s => `<option value="${s.id}">${s.name}</option>`).join('');
        document.getElementById('sessionSubject').innerHTML = html;
        document.getElementById('reportSubject').innerHTML = html;

        // Load batches dynamically
        try {
            const batchResp = await apiCall('/batches');
            const batches = batchResp.batches || [];
            const batchHtml = '<option value="">Select batch...</option>' +
                batches.map(b => `<option value="${b}">${b}</option>`).join('');
            document.getElementById('sessionBatch').innerHTML = batchHtml;
        } catch (e) {
            console.log('Could not load batches, using hardcoded list');
        }
        
        switchPage('pageTeacher');
        showMessage('✅ Login successful!', 'success');
    } catch (error) {
        showMessage('❌ Login failed', 'danger');
    } finally {
        btn.disabled = false;
    }
}

async function loginStudent() {
    console.log('loginStudent clicked');
    const btn = document.getElementById('btnLoginStudent');
    btn.disabled = true;
    const email = document.getElementById('studentEmail').value.trim();
    const password = document.getElementById('studentPassword').value.trim();
    
    if (!email || !password) { btn.disabled = false; return showMessage('Please fill all fields', 'danger'); }
    if (!email.toLowerCase().endsWith('.com')) { btn.disabled = false; return showMessage('Email must end with .com', 'danger'); }

    const up = await checkServer();
    if (!up) { btn.disabled = false; return showMessage('Backend not connected', 'danger'); }

    try {
        const response = await apiCall('/login/student', 'POST', { email, password });
        currentUser = { ...response, type: 'student' };
        document.getElementById('headerStatus').innerHTML = `👨‍🎓 ${email} ${currentUser.student_id ? '<span class="success-badge">✓ Connected</span>' : ''}`;
        
        loadStudentAttendance();
        switchPage('pageStudent');
        showMessage('✅ Login successful!', 'success');
    } catch (error) {
        showMessage('❌ Login failed: ' + (error.message || ''), 'danger');
    } finally {
        btn.disabled = false;
    }
}

async function loginAdmin() {
    console.log('loginAdmin clicked');
    const btn = document.getElementById('btnLoginAdmin');
    btn.disabled = true;
    const email = document.getElementById('adminEmail').value.trim();
    const password = document.getElementById('adminPassword').value.trim();
    
    if (!email || !password) { btn.disabled = false; return showMessage('Please fill all fields', 'danger'); }
    if (!email.toLowerCase().endsWith('.com')) { btn.disabled = false; return showMessage('Email must end with .com', 'danger'); }

    const up = await checkServer();
    if (!up) { btn.disabled = false; return showMessage('Backend not connected', 'danger'); }

    try {
        const response = await apiCall('/login/admin', 'POST', { email, password });
        currentUser = { ...response, type: 'admin' };
        document.getElementById('headerStatus').innerHTML = `👮 ${email} ${currentUser.admin_id ? '<span class="success-badge">✓ Connected</span>' : ''}`;
        
        loadAdminData();
        switchPage('pageAdmin');
        showMessage('✅ Login successful!', 'success');
    } catch (error) {
        showMessage('❌ Login failed: ' + (error.message || ''), 'danger');
    } finally {
        btn.disabled = false;
    }
}

function logout() {
    currentUser = null;
    currentSession = null;
    document.getElementById('headerStatus').innerHTML = 'Backend Connected • Ready to use';
    switchPage('pageLogin');
    showMessage('✅ Logged out', 'info');
}

// ==================== TEACHER FUNCTIONS ====================
async function startSession() {
    const subjectId = document.getElementById('sessionSubject').value;
    const batch = document.getElementById('sessionBatch').value;
    const classTime = document.getElementById('sessionTime').value;
    const location = document.getElementById('sessionLocation').value;
    
    if (!subjectId || !batch || !classTime || !location) {
        return showMessage('❌ Please fill all required fields', 'danger');
    }
    
    try {
        const response = await apiCall('/attendance/start-session', 'POST', {
            teacher_id: currentUser.teacher_id,
            subject_id: parseInt(subjectId),
            batch,
            class_time: classTime,
            classroom_location: location
        });
        
        currentSession = response;
        showMessage(`✅ Session started with ${response.total_students} students`, 'success');
        
        // Generate QR
        try {
            const qrResponse = await apiCall('/qr/generate-session', 'POST', {
                subject_id: parseInt(subjectId),
                batch,
                class_time: classTime
            });
            
            if (qrResponse.qr_image) {
                document.getElementById('qrContainer').innerHTML = 
                    `<img src="data:image/png;base64,${qrResponse.qr_image}" alt="QR Code">`;
                document.getElementById('qrDisplaySection').style.display = 'block';
            }
        } catch (e) {
            console.log('QR generation optional');
        }
        
        // Load students
        loadSessionStudents();
        
    } catch (error) {
        showMessage('Error starting session', 'danger');
    }
}

async function loadSessionStudents() {
    if (!currentSession?.session_id) return;
    
    try {
        const response = await apiCall(`/attendance/session/${currentSession.session_id}`);
        const students = (response.attendances || response.attendance) || [];
        
        // Update student dropdown
        const html = '<option value="">Select student...</option>' +
                     students.map(s => `<option value="${s.student_id}">${s.student_name} (${s.enrollment_id})</option>`).join('');
        document.getElementById('markStudent').innerHTML = html;
        
        // Show mark form
        document.getElementById('markForm').style.display = 'block';
        document.getElementById('noSessionMsg').style.display = 'none';
        
        // Update attendance table
        const tbody = document.getElementById('sessionAttendanceList');
        tbody.innerHTML = students.map(s => `
            <tr>
                <td>${s.student_name}</td>
                <td>${s.enrollment_id}</td>
                <td>${s.status || 'Not marked'}</td>
                <td>${s.marked_at || '-'}</td>
            </tr>
        `).join('') || '<tr><td colspan="4" class="wait-msg">No students in this batch</td></tr>';
        
    } catch (error) {
        console.error('Error loading students:', error);
    }
}

async function markStudentAttendance() {
    if (!currentSession) return showMessage('❌ No active session', 'danger');
    
    const studentId = document.getElementById('markStudent').value;
    const status = document.getElementById('markStatus').value;
    const notes = document.getElementById('markNotes').value;
    
    if (!studentId) return showMessage('❌ Select a student', 'danger');
    
    try {
        await apiCall('/attendance/mark-classroom', 'POST', {
            session_id: currentSession.session_id,
            student_id: parseInt(studentId),
            status,
            teacher_id: currentUser.teacher_id,
            notes
        });
        
        showMessage(`✅ Marked as ${status}`, 'success');
        loadSessionStudents();
        
    } catch (error) {
        showMessage('Error marking attendance', 'danger');
    }
}

async function endSession() {
    if (!currentSession) return showMessage('No active session', 'danger');
    
    try {
        const response = await apiCall('/attendance/end-session', 'POST', {
            session_id: currentSession.session_id
        });
        
        showMessage(`✅ Session ended! Present: ${response.present || 0}, Absent: ${response.absent || 0}`, 'success');
        currentSession = null;
        document.getElementById('qrDisplaySection').style.display = 'none';
        document.getElementById('markForm').style.display = 'none';
        document.getElementById('noSessionMsg').style.display = 'block';
        document.getElementById('sessionAttendanceList').innerHTML = 
            '<tr><td colspan="4" class="wait-msg">No session active</td></tr>';
        
    } catch (error) {
        showMessage('Error ending session', 'danger');
    }
}

async function loadTeacherReport() {
    const subjectId = document.getElementById('reportSubject').value;
    if (!subjectId) {
        document.getElementById('reportTableBody').innerHTML = 
            '<tr><td colspan="6" class="wait-msg">Select a subject</td></tr>';
        return;
    }
    
    try {
        const response = await apiCall(`/attendance/report?subject_id=${subjectId}&teacher_id=${currentUser.teacher_id}`);
        const records = (response.report || []);
        
        document.getElementById('reportTableBody').innerHTML = records.map(r => `
            <tr>
                <td>${r.student_name}</td>
                <td>${r.enrollment_id}</td>
                <td>${r.status}</td>
                <td>${r.attendance_date}</td>
                <td>${r.classroom_location}</td>
                <td>${r.notes || '-'}</td>
            </tr>
        `).join('') || '<tr><td colspan="6" class="wait-msg">No records</td></tr>';
        
    } catch (error) {
        console.error('Error loading report:', error);
    }
} 

// ==================== STUDENT FUNCTIONS ====================
async function loadStudentAttendance() {
    try {
        const response = await apiCall(`/attendance/report?student_id=${currentUser.student_id}`);
        const records = (response.report || []);
        
        document.getElementById('studentAttendanceList').innerHTML = records.map(r => `
            <tr>
                <td>${r.subject_name}</td>
                <td>${r.class_time}</td>
                <td>${r.classroom_location}</td>
                <td>${r.status}</td>
                <td>${r.attendance_date}</td>
                <td>${r.marked_by_teacher}</td>
            </tr>
        `).join('') || '<tr><td colspan="6" class="wait-msg">No attendance records yet</td></tr>';
        
    } catch (error) {
        console.error('Error loading student data:', error);
    }
}

// ==================== QR SCANNING FUNCTIONS ====================
let qrScanner = null;

async function startQRScan() {
    try {
        // Check if QR scanner library is available
        if (typeof Html5QrcodeScanner === 'undefined') {
            showMessage('QR scanner library not loaded. Please refresh the page.', 'danger');
            return;
        }

        // Hide scan button and show scanner
        document.getElementById('qrScanBtn').style.display = 'none';
        document.getElementById('qrScannerContainer').style.display = 'block';

        // Initialize QR scanner
        qrScanner = new Html5QrcodeScanner(
            "qr-reader",
            {
                fps: 10,
                qrbox: { width: 250, height: 250 },
                aspectRatio: 1.0
            },
            false
        );

        qrScanner.render(onScanSuccess, onScanFailure);

        showMessage('📱 QR scanner started. Point your camera at the attendance QR code.', 'info');

    } catch (error) {
        console.error('Error starting QR scan:', error);
        showMessage('Failed to start QR scanner: ' + error.message, 'danger');
    }
}

function onScanSuccess(decodedText, decodedResult) {
    console.log('QR Code scanned:', decodedText);

    // Stop scanning
    stopQRScan();

    // Process the scanned QR code
    processScannedQR(decodedText);
}

function onScanFailure(error) {
    // Ignore scan failures - they're normal
    console.log('QR scan failed:', error);
}

function stopQRScan() {
    if (qrScanner) {
        qrScanner.clear().catch(console.error);
        qrScanner = null;
    }

    // Hide scanner and show scan button
    document.getElementById('qrScannerContainer').style.display = 'none';
    document.getElementById('qrScanBtn').style.display = 'block';
}

async function processScannedQR(qrData) {
    try {
        showMessage('🔄 Processing QR code...', 'info');

        const response = await apiCall('/qr/scan-attendance', 'POST', {
            qr_data: qrData,
            student_id: currentUser.student_id
        });

        if (response.success) {
            showMessage(`✅ ${response.message}`, 'success');

            // Refresh attendance data
            loadStudentAttendance();

            // Show attendance details
            showAttendanceDetails(response);
        } else {
            showMessage(`❌ ${response.message}`, 'danger');
        }

    } catch (error) {
        console.error('Error processing QR:', error);
        showMessage('Failed to mark attendance: ' + error.message, 'danger');
    }
}

function showAttendanceDetails(response) {
    const details = `
        <div class="attendance-success">
            <h4>🎉 Attendance Marked!</h4>
            <p><strong>Subject:</strong> ${response.subject}</p>
            <p><strong>Time:</strong> ${response.time}</p>
            <p><strong>Date:</strong> ${response.date}</p>
            <p><strong>Status:</strong> Present</p>
        </div>
    `;

    // You could show this in a modal or just as a message
    showMessage(details, 'success');
}

// ==================== ADMIN FUNCTIONS ====================
async function loadAdminData() {
    try {
        const teachersResp = await apiCall('/teachers');
        const studentsResp = await apiCall('/students');
        const subjectsResp = await apiCall('/subjects');
        const attendanceResp = await apiCall('/attendance/report');
        
        const teacherList = teachersResp.teachers || [];
        const studentList = studentsResp.students || [];
        const subjectList = subjectsResp.subjects || [];
        const attendanceList = attendanceResp.report || [];
        
        document.getElementById('adminTeachers').textContent = teacherList.length;
        document.getElementById('adminStudents').textContent = studentList.length;
        document.getElementById('adminSubjects').textContent = subjectList.length;
        document.getElementById('adminMarks').textContent = attendanceList.length;
        
        document.getElementById('adminAttendanceList').innerHTML = attendanceList.slice(0, 100).map(r => `
            <tr>
                <td>${r.student_name}</td>
                <td>${r.subject_name}</td>
                <td>${r.status}</td>
                <td>${r.attendance_date}</td>
                <td>${r.marked_by_teacher}</td>
                <td>${r.classroom_location}</td>
            </tr>
        `).join('') || '<tr><td colspan="6" class="wait-msg">No records</td></tr>';
        
    } catch (error) {
        console.error('Error loading admin data:', error);
    }
}

// Initialize
document.getElementById('sessionTime').valueAsDate = new Date();
