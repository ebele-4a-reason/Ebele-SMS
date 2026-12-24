from flask import Flask, jsonify, request         # 1. Add `request` to read incoming JSON bodies.
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError        # 2. Catch duplicate student_code errors cleanly.

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///ebele.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    student_code = db.Column(db.String(40), unique=True, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "full_name": self.full_name,
            "student_code": self.student_code,
        }


@app.route("/")
def home():
    return "Ebele SMS backend is alive!"


@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "service": "ebele-sms"})


@app.route("/api/students", methods=["POST"])      # 3. Only allow POST requests here.
def create_student():
    data = request.get_json(silent=True) or {}   # 4. Parse JSON body safely into a dict.

    full_name = (data.get("full_name") or "").strip()
    student_code = (data.get("student_code") or "").strip()

    if not full_name or not student_code:        # 5. Reject missing required fields with 400.
        return jsonify({"error": "full_name and student_code are required"}), 400

    student = Student(                           # 6. Build a new Student object in memory.
        full_name=full_name,
        student_code=student_code,
    )

    db.session.add(student)                      # 7. Stage the row to be inserted.
    try:
        db.session.commit()                      # 8. Write permanently to SQLite (`ebele.db`).
    except IntegrityError:
        db.session.rollback()                    # 9. Undo failed transaction if code exists.
        return jsonify({"error": "student_code already exists"}), 409

    return jsonify(student.to_dict()), 201       # 10. Return saved record + 201 Created.


@app.route("/api/students", methods=["GET"])       # 11. Only allow GET requests here.
def list_students():
    students = Student.query.order_by(Student.id.desc()).all()  # 12. Fetch all rows from SQLite.
    return jsonify([s.to_dict() for s in students]), 200        # 13. Convert each row to JSON.
  
@app.route("/api/students/<int:student_id>", methods=["GET"])     # 14. URL parameter converted to int.
def get_student(student_id):                                         # 15. Receives that number from the URL.
    student = db.session.get(Student, student_id)                    # 16. Look up primary key in SQLite.
    if not student:                                                  # 17. If None, no row matches that ID.
        return jsonify({"error": "Student not found"}), 404          # 18. Return 404 Not Found JSON.
    return jsonify(student.to_dict()), 200                           # 19. Return the single student.


@app.route("/api/students/<int:student_id>", methods=["DELETE"])  # 20. Same URL, DELETE HTTP method.
def delete_student(student_id):
    student = db.session.get(Student, student_id)                    # 21. Check if the student exists first.
    if not student:
        return jsonify({"error": "Student not found"}), 404          # 22. Avoid crashing on missing ID.

    db.session.delete(student)                                       # 23. Stage the row for deletion.
    db.session.commit()                                              # 24. Permanently remove from SQLite.
    return jsonify({"message": "Student deleted", "id": student_id}), 200  # 25. Confirm deletion.



if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
