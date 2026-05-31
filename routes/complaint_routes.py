from flask import Blueprint, request, jsonify
from datetime import datetime
from pymongo import MongoClient
from dotenv import load_dotenv
from utils.priority_logic import detect_priority
from bson import ObjectId
import cloudinary.uploader
from utils.cloudinary_config import *
import os

load_dotenv()

complaint_bp = Blueprint("complaint_bp", __name__)

# MongoDB Connection
client = MongoClient(os.getenv("MONGO_URI"))
db = client["civicare_ai"]

# Complaints Collection
complaints_collection = db["complaints"]


# CREATE COMPLAINT API
@complaint_bp.route("/create", methods=["POST"])
def create_complaint():

    # FORM DATA
    data = request.form

    # IMAGE FILE
    image = request.files.get("image")

    image_url = ""

    # UPLOAD IMAGE TO CLOUDINARY
    if image:
        upload_result = cloudinary.uploader.upload(image)
        image_url = upload_result["secure_url"]

    # PRIORITY + REASON
    priority, reason = detect_priority(
        category=data.get("category"),
        description=data.get("description"),
        title=data.get("title", "")
    )

    # COMPLAINT OBJECT
    complaint = {
        "title": data.get("title"),
        "description": data.get("description"),
        "category": data.get("category"),
        "location": data.get("location"),
        "phone": data.get("phone", ""),

        "priority": priority,
        "reason": reason,

        " image_url": image_url,

        "status": "Pending",

        "createdAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    # SAVE TO MONGODB
    result = complaints_collection.insert_one(complaint)

    return jsonify({
        "message": "Complaint Saved to MongoDB Successfully",
        "priority": priority,
        "reason": reason,
        "complaint_id": str(result.inserted_id),
        "image_url": image_url
    })


# GET ALL COMPLAINTS API
@complaint_bp.route("/all", methods=["GET"])
def get_all_complaints():

    complaints = []

    all_complaints = complaints_collection.find()

    for complaint in all_complaints:

        complaint["_id"] = str(complaint["_id"])

        complaints.append(complaint)

    return jsonify({
        "total": len(complaints),
        "data": complaints
    })


# UPDATE STATUS API
@complaint_bp.route("/update-status/<id>", methods=["PUT"])
def update_status(id):

    data = request.json

    new_status = data.get("status")

    complaints_collection.update_one(
        {"_id": ObjectId(id)},
        {"$set": {"status": new_status}}
    )

    updated_complaint = complaints_collection.find_one(
        {"_id": ObjectId(id)}
    )

    updated_complaint["_id"] = str(updated_complaint["_id"])

    return jsonify({
        "message": "Complaint Status Updated Successfully",
        "data": updated_complaint
    })


# TRACK COMPLAINT API
@complaint_bp.route("/track/<id>", methods=["GET"])
def track_complaint(id):

    try:

        complaint = complaints_collection.find_one(
            {"_id": ObjectId(id)}
        )

        if not complaint:
            return jsonify({
                "error": "Complaint not found"
            }), 404

        complaint["_id"] = str(complaint["_id"])

        return jsonify(complaint)

    except Exception:

        return jsonify({
            "error": "Invalid complaint ID"
        }), 400


# GET COMPLAINTS BY PHONE
@complaint_bp.route("/mine", methods=["GET"])
def get_my_complaints():

    phone = request.args.get("phone")

    if not phone:
        return jsonify({
            "error": "Phone required"
        }), 400

    complaints = []

    all_complaints = complaints_collection.find(
        {"phone": phone}
    ).sort("createdAt", -1)

    for complaint in all_complaints:

        complaint["_id"] = str(complaint["_id"])

        complaints.append(complaint)

    return jsonify({
        "total": len(complaints),
        "data": complaints
    })