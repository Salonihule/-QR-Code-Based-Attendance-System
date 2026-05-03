from flask import Flask, render_template, request, jsonify
import uuid
import qrcode
import datetime
from database import connect_db

app = Flask(__name__)

# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Register student
@app.route("/register_student", methods=["POST"])
def register_student():

    data = request.json

    db = connect_db()
    cursor = db.cursor()

    query = "INSERT INTO students(id,name,batch) VALUES(%s,%s,%s)"

    cursor.execute(query,(data["id"],data["name"],data["batch"]))

    db.commit()

    return jsonify({"status":"student registered"})


# Create lecture and generate QR
@app.route("/create_lecture", methods=["POST"])
def create_lecture():

    data = request.json

    lecture_id = str(uuid.uuid4())[:8]

    qr_token = str(uuid.uuid4())

    db = connect_db()
    cursor = db.cursor()

    query = """
    INSERT INTO lectures(id,subject,topic,batch,date,time,qr_token)
    VALUES(%s,%s,%s,%s,%s,%s,%s)
    """

    cursor.execute(query,(lecture_id,data["subject"],data["topic"],data["batch"],data["date"],data["time"],qr_token))

    db.commit()

    # generate QR
    img = qrcode.make(qr_token)

    path = "static/qr_"+lecture_id+".png"

    img.save(path)

    return jsonify({
        "lecture_id":lecture_id,
        "qr_token":qr_token,
        "qr_image":path
    })


# Mark attendance
@app.route("/mark_attendance", methods=["POST"])
def mark_attendance():

    data = request.json

    student_id = data["student_id"]
    qr_token = data["qr_token"]

    db = connect_db()
    cursor = db.cursor()

    # find lecture
    cursor.execute("SELECT id FROM lectures WHERE qr_token=%s",(qr_token,))
    lecture = cursor.fetchone()

    if lecture is None:
        return jsonify({"status":"invalid qr"})

    lecture_id = lecture[0]

    # save attendance
    query = """
    INSERT INTO attendance(student_id,lecture_id,scanned_time)
    VALUES(%s,%s,%s)
    """

    cursor.execute(query,(student_id,lecture_id,datetime.datetime.now()))

    db.commit()

    return jsonify({"status":"attendance marked"})


# View attendance
@app.route("/attendance/<student_id>")
def view_attendance(student_id):

    db = connect_db()
    cursor = db.cursor()

    query = """
    SELECT lectures.subject, lectures.topic, attendance.scanned_time
    FROM attendance
    JOIN lectures ON lectures.id = attendance.lecture_id
    WHERE attendance.student_id = %s
    """

    cursor.execute(query,(student_id,))

    data = cursor.fetchall()

    return jsonify(data)


if __name__ == "__main__":
    app.run(debug=True)