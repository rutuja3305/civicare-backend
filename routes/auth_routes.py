from flask import Blueprint, request, jsonify
from pymongo import MongoClient
from dotenv import load_dotenv
import os, random

load_dotenv()

auth_bp = Blueprint("auth_bp", __name__)

client = MongoClient(os.getenv("MONGO_URI"))
db = client["civicare_ai"]
citizens_collection = db["citizens"]

# Temporary OTP store (in memory)
otp_store = {}

# ── CITIZEN: Send OTP ──────────────────────────────────────────
@auth_bp.route("/citizen/send-otp", methods=["POST"])
def send_otp():
    data = request.json
    name = data.get("name", "").strip()
    phone = data.get("phone", "").strip()

    if not name or not phone:
        return jsonify({"error": "Name and phone are required"}), 400

    otp = str(random.randint(100000, 999999))
    otp_store[phone] = {"otp": otp, "name": name}

    # In production this goes to SMS. For now, print to terminal.
    print(f"\n{'='*40}")
    print(f"  OTP for {name} ({phone}): {otp}")
    print(f"{'='*40}\n")

    return jsonify({"message": "OTP sent successfully", "phone": phone, "otp": otp})


# ── CITIZEN: Verify OTP ────────────────────────────────────────
@auth_bp.route("/citizen/verify-otp", methods=["POST"])
def verify_otp():
    data = request.json
    phone = data.get("phone", "").strip()
    otp = data.get("otp", "").strip()

    stored = otp_store.get(phone)

    if not stored:
        return jsonify({"error": "OTP expired or not requested"}), 400

    if stored["otp"] != otp:
        return jsonify({"error": "Invalid OTP"}), 401

    name = stored["name"]

    # Save or update citizen in DB
    citizens_collection.update_one(
        {"phone": phone},
        {"$set": {"name": name, "phone": phone}},
        upsert=True
    )

    # Clear OTP
    del otp_store[phone]

    return jsonify({
        "message": "Login successful",
        "citizen": {"name": name, "phone": phone}
    })


# ── ADMIN: Login ───────────────────────────────────────────────
@auth_bp.route("/admin/login", methods=["POST"])
def admin_login():
    data = request.json
    username = data.get("username", "").strip()
    password = data.get("password", "").strip()

    if username == "admin" and password == "civicare123":
        return jsonify({
            "message": "Admin login successful",
            "role": "admin",
            "name": "Municipal Admin"
        })

    return jsonify({"error": "Invalid credentials"}), 401