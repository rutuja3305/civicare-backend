from pymongo import MongoClient
from datetime import datetime, timedelta
import random

client = MongoClient("mongodb://localhost:27017/")
db = client["civicare_ai"]
collection = db["complaints"]

complaints = [
    {"title": "Transformer Fire Near School", "description": "Electric sparks and fire near primary school, children at risk", "category": "Electricity", "location": "Pune - Kothrud", "priority": "High", "reason": "Fire near school poses immediate danger to children", "status": "Pending"},
    {"title": "Gas Leakage in Apartment", "description": "Strong smell of gas in building, residents evacuated", "category": "Gas", "location": "Pune - Wakad", "priority": "High", "reason": "Gas leakage risk of explosion in residential area", "status": "In Progress"},
    {"title": "Flooding on Main Road", "description": "Road completely flooded, vehicles stuck, no drainage", "category": "Drainage", "location": "Pune - Hinjewadi", "priority": "High", "reason": "Flooding blocking major road causing safety hazard", "status": "Pending"},
    {"title": "Broken Streetlight", "description": "Streetlight not working for 3 days, area is dark at night", "category": "Electricity", "location": "Pune - Baner", "priority": "Medium", "reason": "Streetlight failure causes safety concern at night", "status": "Pending"},
    {"title": "Large Pothole on Road", "description": "Big pothole causing accidents, two bikes fell already", "category": "Roads", "location": "Pune - Aundh", "priority": "Medium", "reason": "Pothole causing accidents needs urgent repair", "status": "In Progress"},
    {"title": "Garbage Not Collected", "description": "Garbage not picked up for 5 days, smell and mosquitoes", "category": "Sanitation", "location": "Pune - Shivajinagar", "priority": "Low", "reason": "Garbage collection delay causing hygiene issue", "status": "Resolved"},
    {"title": "Water Supply Disruption", "description": "No water supply since morning in entire colony", "category": "Water", "location": "Pune - Hadapsar", "priority": "Medium", "reason": "Water supply disruption affecting entire colony", "status": "Pending"},
    {"title": "Dog Attack Incident", "description": "Stray dogs attacking residents near park, child bitten", "category": "Animal Control", "location": "Pune - Viman Nagar", "priority": "High", "reason": "Child bitten by stray dog requires immediate action", "status": "In Progress"},
    {"title": "Broken Water Pipeline", "description": "Water pipeline burst, water wasting on road since yesterday", "category": "Water", "location": "Pune - Karve Nagar", "priority": "Medium", "reason": "Burst pipeline causing water wastage and road damage", "status": "Pending"},
    {"title": "Park Bench Damaged", "description": "Benches in public park broken, elderly people cannot sit", "category": "Maintenance", "location": "Pune - Deccan", "priority": "Low", "reason": "Minor infrastructure damage with no immediate danger", "status": "Pending"},
    {"title": "Sewer Overflow on Street", "description": "Sewage overflowing on main street, health hazard for residents", "category": "Drainage", "location": "Pune - Bibwewadi", "priority": "High", "reason": "Sewage overflow is serious public health hazard", "status": "Pending"},
    {"title": "Traffic Signal Not Working", "description": "Traffic signal broken at busy intersection causing accidents", "category": "Traffic", "location": "Pune - FC Road", "priority": "Medium", "reason": "Broken signal at busy intersection causes accidents", "status": "In Progress"},
]

# Add timestamps
for i, c in enumerate(complaints):
    c["createdAt"] = datetime.now() - timedelta(days=random.randint(0, 10))

collection.insert_many(complaints)
print(f"✅ Inserted {len(complaints)} complaints into MongoDB")