# 🛡️ JobShield AI — Fake Job Detection System

A full-stack AI-powered web application that detects fraudulent job postings using a
rule-based fraud detection engine. No API key required — works 100% offline!

---

## 📁 Project Structure

```
fake-job-detector/
├── app.py                  # Flask backend + Rule-based AI engine
├── requirements.txt        # Python dependencies (only Flask!)
├── README.md               # This file
├── templates/
│   └── index.html          # Full dashboard UI
└── static/
    ├── css/
    │   └── style.css       # Premium UI styles
    └── js/
        └── app.js          # Frontend logic
```

---

## ⚙️ Setup & Installation

### Step 1 — Install dependencies
```bash
pip install flask
```

### Step 2 — Run the server
```bash
python app.py
```

### Step 3 — Open browser
```
http://localhost:5000
```

That's it! No API key needed. ✅

---

## 🔌 API Endpoints

### GET /api/status
Health check — confirms engine is running.

**Response:**
```json
{
  "status": "running",
  "service": "JobShield AI",
  "engine": "Rule-Based Fraud Detection",
  "categories_checked": ["payment_request", "unrealistic_salary", ...]
}
```

---

### POST /analyze
Main analysis endpoint used by the frontend.

**Request:**
```json
{
  "job_description": "Paste full job posting text here..."
}
```

**Response:**
```json
{
  "prediction": "Fake Job Posting",
  "confidence": 92,
  "risk_level": "High",
  "explanation": "This posting requests a fee and bank details from the applicant...",
  "red_flags": ["Requests payment from applicant", "Unrealistic salary claims"],
  "positive_signals": [],
  "fraud_score": 75
}
```

**Error Response:**
```json
{
  "error": "Job description too short."
}
```

---

### GET /api/analyze?text=...
Quick test via browser URL — no need for Postman.

**Example:**
```
http://localhost:5000/api/analyze?text=Earn+5000+weekly+no+experience+pay+fee
```

---

## 🧠 How The Detection Engine Works

The engine uses **weighted regex pattern matching** across 6 fraud categories:

| Category               | Weight | What It Detects                          |
|------------------------|--------|------------------------------------------|
| Payment Request        | 35 pts | Fee to apply, registration costs         |
| Sensitive Info Request | 30 pts | Bank details, SSN, ID card requests      |
| Unrealistic Salary     | 25 pts | $500/day, guaranteed income claims       |
| Suspicious Contact     | 20 pts | Gmail/Yahoo for corporate, no interview  |
| Urgency Language       | 15 pts | CAPS, !!!, "hurry", "limited slots"      |
| Missing Company Info   | 15 pts | No company name, address, or website     |

**Scoring Logic:**
- Score ≥ 45 → **Fake Job Posting** (High/Medium Risk)
- Score < 45 → **Real Job Posting** (Low/Medium Risk)
- Confidence = derived from fraud score (0–95%)

---

## 🚀 Tech Stack

| Layer     | Technology                            |
|-----------|---------------------------------------|
| Frontend  | HTML5, CSS3, Bootstrap 5, Vanilla JS  |
| Backend   | Python 3, Flask                       |
| AI Engine | Rule-Based Regex Pattern Matching     |
| Fonts     | Cormorant Garamond + Plus Jakarta Sans|
| Icons     | Inline SVG                            |

---

## ✨ Features

- ✅ Instant fraud detection — no API key, no internet needed
- ✅ 6 weighted fraud detection categories
- ✅ Confidence score with animated progress bar
- ✅ Animated SVG risk gauge (Low / Medium / High)
- ✅ Red flags + positive signals breakdown
- ✅ 4 built-in example job descriptions (2 fake, 2 real)
- ✅ Word count + character counter
- ✅ Trusted job platforms section (LinkedIn, Indeed, Naukri, etc.)
- ✅ Loading animation with step indicators
- ✅ Full error handling
- ✅ Responsive — works on mobile, tablet, desktop
- ✅ GET + POST API endpoints

---

## 📝 Input Rules

- Minimum: 30 characters
- Maximum: 5,000 characters (auto-truncated)
- Supports any language pattern in English

---

## 👨‍💻 Project Info

- **Type:** Final Year Computer Science Project
- **Domain:** Artificial Intelligence / Fraud Detection
- **Stack:** Full-Stack Web Application
- **Engine:** Rule-Based NLP Pattern Matching