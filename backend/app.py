from flask import Flask, jsonify

app = Flask(__name__)


@app.route("/")
def home():
    return "Ebele SMS backend is alive!"


@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "service": "ebele-sms"})


if __name__ == "__main__":
    app.run(debug=True)
