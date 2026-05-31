from flask import Flask
from flask_cors import CORS
from pymongo import MongoClient
from dotenv import load_dotenv
import os

from routes.complaint_routes import complaint_bp
from routes.auth_routes import auth_bp   

load_dotenv()

app = Flask(__name__)
CORS(app)

client = MongoClient(os.getenv("MONGO_URI"))

db = client["civicare_ai"]

app.register_blueprint(complaint_bp, url_prefix="/api/complaints")
app.register_blueprint(auth_bp, url_prefix="/api/auth") 
@app.route("/")
def home():
    return {"message": "MongoDB Connected Successfully"}

if __name__ == "__main__":
    app.run(debug=True)