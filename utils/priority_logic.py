import requests
import json
import os
import re
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"


def detect_priority(category, description, title=""):
    # Try Groq AI first if key exists
    if GROQ_API_KEY:
        try:
            result = groq_detect(category, description, title)
            if result:
                return result
        except Exception as e:
            print(f"Groq failed, switching to scoring engine: {e}")

    # Fall back to smart scoring engine
    return scoring_engine(category, description, title)


# ── GROQ AI ───────────────────────────────────────────────────
def groq_detect(category, description, title):
    prompt = f"""You are an AI assistant for a municipal civic complaint system in India.

Analyze this complaint and return ONLY a JSON object. No extra text, no markdown.

Complaint:
Title: {title}
Category: {category}
Description: {description}

Priority Rules:
- High: fire, gas leakage, flood, accident, electric shock, medical emergency, child safety, sewage overflow, building collapse, harassment
- Medium: pothole, broken streetlight, water supply issue, traffic signal, drainage block, stray animals, broken pipeline
- Low: garbage collection delay, park maintenance, minor road crack, noise complaint, bench repair

Return exactly this JSON:
{{"priority": "High", "reason": "one clear sentence explaining why"}}

Priority must be exactly one of: High, Medium, Low"""

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    body = {
        "model": "llama3-8b-8192",
        "messages": [
            {
                "role": "system",
                "content": "You are a civic complaint classifier. Always respond with valid JSON only."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.1,
        "max_tokens": 150
    }

    response = requests.post(
        GROQ_URL,
        headers=headers,
        json=body,
        timeout=10
    )

    if response.status_code != 200:
        print(f"Groq API Error: {response.status_code}")
        return None

    data = response.json()
    text = data["choices"][0]["message"]["content"].strip()

    # Clean markdown if present
    if "```json" in text:
        text = text.split("```json")[1].split("```")[0].strip()
    elif "```" in text:
        text = text.split("```")[1].split("```")[0].strip()

    result = json.loads(text)

    priority = result.get("priority", "Medium")
    reason = result.get("reason", "Priority assigned by AI")

    if priority not in ["High", "Medium", "Low"]:
        priority = "Medium"

    print(f"✅ Groq AI → Priority: {priority}")
    print(f"✅ Reason: {reason}")

    return priority, reason


# ── SMART SCORING ENGINE ──────────────────────────────────────
def scoring_engine(category, description, title):
    text = f"{title} {description}".lower()
    score = 0
    reasons = []

    # Critical keywords → +10 each
    critical = [
        "fire", "explosion", "blast", "gas leak", "electrocution",
        "electric shock", "collapse", "flood", "drowning", "accident",
        "child stuck", "harassment", "assault", "sewage overflow",
        "chemical", "poisoning", "medical emergency", "unconscious",
        "building collapse", "roof collapse", "short circuit"
    ]
    for word in critical:
        if word in text:
            score += 10
            reasons.append(f"critical hazard: {word}")

    # High risk keywords → +5 each
    high_risk = [
        "spark", "smoke", "burning", "leakage", "overflow",
        "dangerous", "urgent", "emergency", "children", "school",
        "hospital", "elderly", "injured", "blocked road",
        "no water", "no electricity", "power outage"
    ]
    for word in high_risk:
        if word in text:
            score += 5
            reasons.append(f"high risk: {word}")

    # Medium keywords → +2 each
    medium_risk = [
        "pothole", "streetlight", "broken light", "drainage",
        "traffic", "signal", "stray dog", "stray animal",
        "broken pipe", "water supply", "garbage", "dirty",
        "noise", "dust", "construction"
    ]
    for word in medium_risk:
        if word in text:
            score += 2
            reasons.append(f"medium issue: {word}")

    # Category weight
    category_scores = {
        "Electricity": 6,
        "Gas":         8,
        "Water":       4,
        "Drainage":    3,
        "Roads":       2,
        "Sanitation":  2,
        "Traffic":     2,
        "Animal Control": 3,
        "Maintenance": 1,
        "Other":       1
    }
    score += category_scores.get(category, 1)

    # Intensity words → +3 each
    intensity = [
        "very", "extremely", "severe", "major",
        "serious", "critical", "huge", "massive"
    ]
    for word in intensity:
        if word in text:
            score += 3

    # Negation check → -8 each
    negations = [
        "no fire", "no risk", "not dangerous",
        "not urgent", "minor", "small issue"
    ]
    for neg in negations:
        if neg in text:
            score -= 8
            reasons.append(f"negation: {neg}")

    # Determine priority
    if score >= 12:
        priority = "High"
        reason = (
            f"High-risk complaint detected — "
            f"{reasons[0] if reasons else 'severe issue identified'}. "
            f"Immediate municipal attention required."
        )
    elif score >= 5:
        priority = "Medium"
        reason = (
            f"Moderate civic issue — "
            f"{reasons[0] if reasons else 'infrastructure problem detected'}. "
            f"Should be addressed within standard timeframe."
        )
    else:
        priority = "Low"
        reason = (
            f"Low urgency complaint — "
            f"{reasons[0] if reasons else 'routine maintenance issue'}. "
            f"Can be scheduled for regular service."
        )

    print(f"🤖 Scoring Engine → Score: {score} | Priority: {priority}")
    print(f"📝 Reason: {reason}")

    return priority, reason