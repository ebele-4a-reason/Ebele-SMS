from flask import Flask

app = Flask(__name__)


@app.route("/")
def home():
    return "Ebele SMS backend is alive!"


if __name__ == "__main__":
    app.run(debug=True)
