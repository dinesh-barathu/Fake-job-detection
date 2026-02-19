from flask import Flask, request, jsonify, render_template
import re
import json

app = Flask(__name__)

# ══════════════════════════════════════════════════════════
#  NO API KEY NEEDED — Pure rule-based AI detection engine
#  Uses weighted scoring across 6 fraud indicator categories
# ══════════════════════════════════════════════════════════

# ─── Fraud Indicator Rules ────────────────────────────────────────────────────

FAKE_PATTERNS = {
    "payment_request": {
        "weight": 35,
        "patterns": [
            r"pay\s*(a\s*)?(one.time|registration|training|starter|joining|processing|upfront)\s*(fee|cost|charge|kit)",
            r"(fee|deposit|payment|purchase)\s*(is\s*)?(required|needed|mandatory)\s*(to\s*(apply|start|begin|join))?",
            r"refundable\s*after\s*(your\s*)?(first\s*)?(pay|paycheck|salary)",
            r"send\s*(us\s*)?\$\d+",
            r"buy\s*(our\s*)?(starter|training|kit|package|materials)",
            r"background\s*check\s*(fee|processing|cost|charge)",
            r"wire\s*(transfer|money)",
        ],
        "label": "Requests payment or fee from applicant"
    },
    "unrealistic_salary": {
        "weight": 25,
        "patterns": [
            r"earn\s*\$\s*\d{3,}[\s\-]*(\$\s*\d{3,})?\s*(per\s*)?(day|daily|week|weekly|hour)",
            r"\$\s*\d{3,}\s*(to|\-)\s*\$\s*\d{3,}\s*per\s*(day|week|hour)",
            r"(make|earn|income|salary)\s*(of\s*)?\$\s*[\d,]+\s*(a\s*)?(day|daily|week|weekly)",
            r"guaranteed\s*(income|salary|earning|pay|money|\$)",
            r"unlimited\s*(earning|income|potential|money)",
            r"(work|working)\s*(just\s*)?\d+\s*(hour|hr)s?\s*(a\s*day|daily|per\s*day)",
        ],
        "label": "Promises unrealistic salary or earnings"
    },
    "sensitive_info_request": {
        "weight": 30,
        "patterns": [
            r"(send|provide|submit|share|give)\s*(your\s*)?(bank\s*(account|details|info|number)|account\s*number)",
            r"(SSN|social\s*security\s*number|social\s*security)",
            r"(send|provide|submit)\s*(your\s*)?(credit\s*card|debit\s*card)",
            r"(photo\s*ID|national\s*ID|passport\s*copy|id\s*proof)\s*(required|needed|mandatory|to apply)",
            r"(date\s*of\s*birth|DOB)\s*(required|needed|for\s*(verification|application))",
            r"whatsapp\s*(me|us|number|chat|apply|contact)",
        ],
        "label": "Requests sensitive personal or financial information"
    },
    "suspicious_language": {
        "weight": 15,
        "patterns": [
            r"(no|zero)\s*(experience|qualification|degree|skill)s?\s*(needed|required|necessary)",
            r"(urgent|immediate|asap|hurry|limited\s*slots|filling\s*fast|apply\s*now\s*before)",
            r"(life[\s\-]?changing|dream\s*(job|opportunity)|once\s*in\s*a\s*lifetime)",
            r"(100%|fully?)\s*(legitimate|legal|genuine|real|guaranteed)",
            r"don.t\s*miss\s*(this|out)",
            r"positions?\s*(fill|filling|filled)\s*fast",
            r"(!!+|\?\?+|CAPS\s*LOCK)",
        ],
        "label": "Uses high-pressure or suspicious urgency language"
    },
    "missing_company_info": {
        "weight": 15,
        "patterns": [
            r"^(?!.*(inc\.|llc|ltd|corp|company|organization|department|university|institute)).{0,500}$",
        ],
        "label": "Missing legitimate company information"
    },
    "suspicious_contact": {
        "weight": 20,
        "patterns": [
            r"(apply|contact|email|send|reach)\s*(at\s*|to\s*|us\s*at\s*)?[\w\.\-]+@(gmail|yahoo|hotmail|outlook|ymail|aol)\.(com|net)",
            r"no\s*(interview|interviews)\s*(required|needed|necessary)",
            r"start\s*(immediately|today|right\s*away|instantly)\s*(no\s*interview)?",
        ],
        "label": "Uses personal email or skips standard hiring process"
    }
}

REAL_SIGNALS = [
    (r"(apply\s*(at|on|via|through)\s*)?(www\.|https?://)[\w\.\-]+\.(com|org|gov|edu)", "Has official company website"),
    (r"(bachelor|master|phd|degree|diploma)\s*(in\s*[\w\s]+)?\s*(required|preferred|needed)", "Requires formal education qualifications"),
    (r"\d+\+?\s*years?\s*(of\s*)?(experience|exp)\s*(in|with|required)", "Specifies clear experience requirements"),
    (r"(health|dental|vision)\s*(insurance|coverage|benefits?)", "Mentions legitimate employee benefits"),
    (r"(401k|pension|retirement|pto|paid\s*time\s*off|vacation\s*days?)", "Offers standard employment benefits"),
    (r"(background\s*check(?!\s*(fee|cost|charge))|drug\s*test)\s*(required|may\s*be)", "Standard background check (no fee)"),
    (r"(equal\s*opportunity|eoe|diversity|inclusion)", "Mentions equal opportunity employment"),
    (r"(salary|compensation)\s*(range|between|\:)\s*\$[\d,]+", "Provides transparent salary range"),
    (r"(interview|screening|hiring\s*process|application\s*process)", "Describes proper hiring process"),
    (r"(no\s*(fee|cost|charge|payment)\s*(to\s*)?(apply|applicants?)|free\s*to\s*apply)", "Explicitly states no application fee"),
]


def analyze_text(text):
    text_lower = text.lower()
    score = 0
    red_flags = []
    positive_signals = []
    triggered_categories = []

    # ── Check fake patterns ──
    for category, data in FAKE_PATTERNS.items():
        for pattern in data["patterns"]:
            if re.search(pattern, text_lower, re.IGNORECASE | re.DOTALL):
                score += data["weight"]
                if data["label"] not in red_flags:
                    red_flags.append(data["label"])
                triggered_categories.append(category)
                break  # one match per category is enough

    # ── Check real signals ──
    for pattern, label in REAL_SIGNALS:
        if re.search(pattern, text_lower, re.IGNORECASE):
            score -= 8
            positive_signals.append(label)

    # ── Bonus checks ──
    # All caps words (shouting = suspicious)
    caps_words = len(re.findall(r'\b[A-Z]{3,}\b', text))
    if caps_words > 5:
        score += 8
        if "Uses excessive capitalization (shouting)" not in red_flags:
            red_flags.append("Uses excessive capitalization (shouting)")

    # Exclamation marks
    exclamations = text.count("!")
    if exclamations > 3:
        score += 5
        if "Excessive use of exclamation marks" not in red_flags:
            red_flags.append("Excessive use of exclamation marks")

    # Very short posting (real jobs have details)
    if len(text.split()) < 60:
        score += 10
        red_flags.append("Job description is unusually short and vague")

    # Clamp score
    score = max(0, min(100, score))

    # ── Determine verdict ──
    if score >= 45:
        prediction = "Fake Job Posting"
        risk_level = "High" if score >= 65 else "Medium"
        confidence = min(95, 50 + score)
    else:
        prediction = "Real Job Posting"
        risk_level = "Low" if score <= 20 else "Medium"
        confidence = min(95, 95 - score)

    # ── Generate explanation ──
    if prediction == "Fake Job Posting":
        if "payment_request" in triggered_categories and "sensitive_info_request" in triggered_categories:
            explanation = (
                "This posting shows strong signs of fraud — it requests both a payment fee and sensitive personal information. "
                "Legitimate employers never ask applicants to pay money or share bank/ID details upfront. "
                "This is a classic advance-fee or identity theft scam."
            )
        elif "payment_request" in triggered_categories:
            explanation = (
                "This job posting requests a payment or fee from the applicant, which is a major fraud indicator. "
                "No legitimate employer charges candidates to apply, register, or access training materials. "
                "This is likely an advance-fee scam."
            )
        elif "unrealistic_salary" in triggered_categories:
            explanation = (
                "The salary claims in this posting are unrealistic and do not match industry standards. "
                "Fraudulent postings often promise unusually high income for minimal work to attract victims. "
                "Treat this opportunity with extreme caution."
            )
        else:
            explanation = (
                f"This posting triggered {len(red_flags)} fraud indicators including suspicious language patterns and missing legitimate company details. "
                "Real job postings include verifiable company information, clear job requirements, and a formal hiring process. "
                "We recommend verifying this employer independently before proceeding."
            )
    else:
        if positive_signals:
            explanation = (
                f"This posting shows {len(positive_signals)} positive legitimacy signals including clear qualifications, benefits, and proper hiring procedures. "
                "The language is professional and the job requirements are realistic and specific. "
                "However, always verify the company independently before sharing personal information."
            )
        else:
            explanation = (
                "This posting does not trigger major fraud indicators and appears to be a legitimate job listing. "
                "The description is professional with realistic expectations. "
                "As always, research the company and never pay fees to apply for any job."
            )

    return {
        "prediction": prediction,
        "confidence": int(confidence),
        "risk_level": risk_level,
        "explanation": explanation,
        "red_flags": red_flags[:6],
        "positive_signals": positive_signals[:6],
        "fraud_score": int(score)
    }


# ── GET endpoint — health check / info ──────────────────────────────────────
@app.route("/api/status", methods=["GET"])
def status():
    return jsonify({
        "status": "running",
        "service": "JobShield AI",
        "version": "2.0",
        "engine": "Rule-Based Fraud Detection",
        "categories_checked": list(FAKE_PATTERNS.keys()),
        "real_signals_checked": len(REAL_SIGNALS)
    })


# ── POST endpoint — main analysis ────────────────────────────────────────────
@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    job_desc = data.get("job_description", "").strip()

    if not job_desc:
        return jsonify({"error": "job_description field is required"}), 400

    if len(job_desc) < 30:
        return jsonify({"error": "Job description too short. Please provide at least 30 characters."}), 400

    if len(job_desc) > 5000:
        job_desc = job_desc[:5000]

    result = analyze_text(job_desc)
    return jsonify(result)


# ── GET endpoint — analyze via URL param (for testing) ──────────────────────
@app.route("/api/analyze", methods=["GET"])
def analyze_get():
    job_desc = request.args.get("text", "").strip()

    if not job_desc:
        return jsonify({"error": "Provide text as URL parameter: /api/analyze?text=your+job+description"}), 400

    if len(job_desc) < 30:
        return jsonify({"error": "Text too short."}), 400

    result = analyze_text(job_desc)
    return jsonify(result)


@app.route("/")
def index():
    return render_template("index.html")


if __name__ == "__main__":
    print("\n==========================================")
    print("  JobShield AI: http://localhost:5000")
    print("  NO API KEY NEEDED - Runs fully offline!")
    print("  GET  /api/status  - Health check")
    print("  POST /analyze     - Analyze job posting")
    print("  GET  /api/analyze?text=... - Quick test")
    print("==========================================\n")
    app.run(debug=True, port=5000)