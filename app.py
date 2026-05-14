from dotenv import load_dotenv
load_dotenv()

from flask import Flask, render_template, jsonify
from flask_jwt_extended import JWTManager
from flask_cors import CORS
import pickle

from config import Config
from models.user import bcrypt, init_db
from utils.jwt_helper import jwt_required_json
from utils.mail_helper import mail
from routes.auth import auth_bp
from routes.predict import predict_bp
from routes.email_report import email_bp

results = pickle.load(open("ml/results.pkl", "rb"))

app = Flask(__name__)
app.config.from_object(Config)

CORS(app)
JWTManager(app)
bcrypt.init_app(app)
mail.init_app(app)
init_db()

app.register_blueprint(auth_bp,    url_prefix="/api")
app.register_blueprint(predict_bp, url_prefix="/api")
app.register_blueprint(email_bp,   url_prefix="/api")

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/performance")
def performance():
    return render_template("performance.html", results=results)

@app.route("/login")
def login_page():
    return render_template("login.html")

@app.route("/api/verify-token", methods=["GET"])
@jwt_required_json
def verify_token():
    return jsonify({"valid": True}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)