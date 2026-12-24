from flask import Flask, jsonify    # 1. Import Flask and JSON helper.
from flask_sqlalchemy import SQLAlchemy  # 2. Import SQLAlchemy ORM extension.

app = Flask(__name__) 
# 3. Create the Flask app.
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///ebele.db"  # 4. Point to SQLite file.
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False          # 5. Disable legacy signal overhead.

db = SQLAlchemy(app)                             # 6. Connect SQLAlchemy to `app`.


class Student(db.Model):                         # 7. Define a `students` table as a class.
    id = db.Column(db.Integer, primary_key=True) # 8. Unique auto-incrementing row ID.
    full_name = db.Column(db.String(120), nullable=False)     # 9. Required text (max 120 chars).
    student_code = db.Column(db.String(40), unique=True, nullable=False)  # 10. No duplicate IDs.

    def to_dict(self):                           # 11. Helper to turn a row into JSON-safe dict.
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


if __name__ == "__main__":
    with app.app_context():                      # 12. Enter Flask's context for DB commands.
        db.create_all()                          # 13. Create `ebele.db` and missing tables.
    app.run(debug=True)
