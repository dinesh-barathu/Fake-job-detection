var EXAMPLES = {
  fake1: "URGENT HIRING - Work From Home Data Entry Agent!\n\nWe are looking for motivated individuals to join our team as home-based data entry agents. No experience needed!\n\nEarn $500-$2000 per week working just 2-3 hours a day from home!\n\nRequirements:\n- Must be 18+\n- Basic computer skills\n- PayPal or bank account required\n\nTo get started, pay a one-time $49 registration and training kit fee. This is refundable after your first paycheck!\n\nSend your full name, home address, bank account details, and a photo ID to: jobs.homeworker@gmail.com\n\nHurry! Limited slots available. Don't miss this life-changing opportunity!!!",
  fake2: "IMMEDIATE OPENING: Social Media Marketing Manager - $8,000/month\n\nA global Fortune 500 company is hiring remote marketing managers. Start immediately - no interviews required!\n\nJob Duties:\n- Post on social media for 1-2 hours daily\n- Earn GUARANTEED $8000/month plus bonuses\n- No experience, no degree needed\n\nApply now by sending your SSN, date of birth, and credit card info for background check processing fee of $75.\n\nThis is 100% legitimate and BBB approved. Apply before midnight tonight - positions fill fast.\n\nWhatsApp: +1-555-0198 | Email: hr.recruiter22@ymail.com",
  real1: "Software Engineer II - Backend Systems\nCompany: Stripe, Inc. | Location: San Francisco, CA (Hybrid) | Salary: $150,000-$190,000 + equity\n\nAbout Stripe:\nStripe builds the economic infrastructure for the internet.\n\nResponsibilities:\n- Design, build, and own backend systems that power Stripe payments infrastructure\n- Collaborate with cross-functional teams including product, design, and data\n- Conduct code reviews, write technical documentation\n- Mentor junior engineers\n\nRequirements:\n- 3+ years of experience in backend software development\n- Proficiency in Ruby, Go, or Java\n- Strong understanding of distributed systems\n- BS/MS in Computer Science or equivalent experience\n\nBenefits: Health/dental/vision, 401k matching, 20 days PTO, $2,000 learning stipend\n\nApply at stripe.com/jobs | No fees required",
  real2: "Marketing Coordinator\nOrganization: City of Austin | Department: Communications\nSalary: $52,000-$62,000/year | Job Type: Full-time, Permanent\n\nThe City of Austin is seeking a Marketing Coordinator to support public awareness campaigns.\n\nKey Responsibilities:\n- Develop social media content across official city platforms\n- Write press releases, newsletters, and public-facing communications\n- Coordinate with vendors, photographers, and event partners\n- Track and report campaign analytics monthly\n\nMinimum Qualifications:\n- Bachelor degree in Marketing, Communications, or related field\n- 2 years of professional marketing experience\n- Must pass a standard background check (no fee to applicants)\n\nApply online at austintexas.gov/jobs - No application fee"
};

var lastInput = "";

document.addEventListener("DOMContentLoaded", function () {
  var ta = document.getElementById("jobInput");
  function updateMeta() {
    var val = ta.value;
    var chars = val.length;
    var words = val.trim() ? val.trim().split(/\s+/).length : 0;
    document.getElementById("charCount").textContent = chars + " / 5000";
    document.getElementById("wordCount").textContent = words + " words";
    if (chars > 5000) ta.value = ta.value.substring(0, 5000);
  }
  ta.addEventListener("input", updateMeta);
  ta.addEventListener("keyup", updateMeta);
  ta.addEventListener("paste", function () { setTimeout(updateMeta, 50); });
  ta.addEventListener("cut", function () { setTimeout(updateMeta, 50); });
});

function loadExample(key) {
  var ta = document.getElementById("jobInput");
  ta.value = EXAMPLES[key];
  var chars = ta.value.length;
  var words = ta.value.trim().split(/\s+/).length;
  document.getElementById("charCount").textContent = chars + " / 5000";
  document.getElementById("wordCount").textContent = words + " words";
  ta.focus();
}

function clearInput() {
  document.getElementById("jobInput").value = "";
  document.getElementById("charCount").textContent = "0 / 5000";
  document.getElementById("wordCount").textContent = "0 words";
  showIdle();
}

function analyzeJob() {
  var input = document.getElementById("jobInput").value.trim();
  if (!input || input.length < 30) {
    alert("Please paste a job description (at least 30 characters).");
    return;
  }
  lastInput = input;
  setLoading(true);
  showLoading();
  animateSteps();

  fetch("/analyze", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ job_description: input })
  })
  .then(function(r) {
    return r.json().then(function(d) { return { ok: r.ok, data: d }; });
  })
  .then(function(res) {
    setLoading(false);
    if (res.data.error) { showError(res.data.error); return; }
    displayResults(res.data);
  })
  .catch(function(err) {
    setLoading(false);
    showError("Cannot connect to Flask server. Make sure app.py is running on port 5000.");
  });
}

function retryAnalysis() {
  if (lastInput) { document.getElementById("jobInput").value = lastInput; analyzeJob(); }
  else showIdle();
}

function animateSteps() {
  ["step1","step2","step3"].forEach(function(id) {
    var el = document.getElementById(id);
    if (el) el.classList.remove("active");
  });
  function activate(id, delay) {
    setTimeout(function() {
      var prev = {"step2":"step1","step3":"step2"}[id];
      if (prev) { var p = document.getElementById(prev); if (p) p.classList.remove("active"); }
      var el = document.getElementById(id);
      if (el) el.classList.add("active");
    }, delay);
  }
  activate("step1", 0);
  activate("step2", 1100);
  activate("step3", 2300);
}

function displayResults(data) {
  var isFake = data.prediction === "Fake Job Posting";
  var confidence = data.confidence;
  var risk = data.risk_level;

  // Verdict card
  var vc = document.getElementById("verdictCard");
  vc.className = "verdict-card " + (isFake ? "is-fake" : "is-real");

  var glow = document.getElementById("verdictGlow");
  glow.className = "verdict-glow " + (isFake ? "glow-fake" : "glow-real");

  var iconWrap = document.getElementById("verdictIconWrap");
  iconWrap.className = "verdict-icon-wrap " + (isFake ? "icon-fake" : "icon-real");
  document.getElementById("verdictEmoji").textContent = isFake ? "🚨" : "✅";

  var vh = document.getElementById("verdictHeadline");
  vh.textContent = data.prediction;
  vh.style.color = isFake ? "#dc2626" : "#059669";

  document.getElementById("verdictSub").textContent = isFake
    ? "This posting shows signs of employment fraud"
    : "This posting appears to be legitimate";

  // Score
  var bs = document.getElementById("bigScore");
  bs.textContent = confidence + "%";
  bs.style.color = isFake ? "#dc2626" : "#059669";

  var rt = document.getElementById("riskTag");
  rt.textContent = risk.toUpperCase() + " RISK";
  rt.className = "risk-tag rtag-" + risk.toLowerCase();

  // Gauge
  animateGauge(confidence);
  document.getElementById("gaugeCenterVal").textContent = confidence;

  // Confidence bar
  var cb = document.getElementById("confBigNum");
  cb.textContent = confidence + "%";
  cb.style.color = isFake ? "#dc2626" : "#059669";

  setTimeout(function() {
    var fill = document.getElementById("confFill");
    fill.style.width = confidence + "%";
    fill.className = "conf-fill " + (isFake ? "fill-fake" : "fill-real");
  }, 150);

  document.getElementById("confVerdictText").textContent = isFake
    ? "The AI engine is " + confidence + "% confident this is a fraudulent posting."
    : "The AI engine is " + confidence + "% confident this is a legitimate posting.";

  // Explanation
  document.getElementById("explText").textContent = data.explanation;

  // Red flags
  var rl = document.getElementById("redFlagsList");
  rl.innerHTML = "";
  var flags = data.red_flags || [];
  document.getElementById("redCount").textContent = flags.length;
  if (flags.length > 0) {
    flags.forEach(function(f) {
      var li = document.createElement("li");
      li.className = "flag-danger-item";
      li.textContent = "⚠ " + f;
      rl.appendChild(li);
    });
  } else {
    var li = document.createElement("li");
    li.className = "flag-empty";
    li.textContent = "No red flags detected";
    rl.appendChild(li);
  }

  // Positive signals
  var gl = document.getElementById("greenList");
  gl.innerHTML = "";
  var sigs = data.positive_signals || [];
  document.getElementById("greenCount").textContent = sigs.length;
  if (sigs.length > 0) {
    sigs.forEach(function(s) {
      var li = document.createElement("li");
      li.className = "flag-success-item";
      li.textContent = "✓ " + s;
      gl.appendChild(li);
    });
  } else {
    var li = document.createElement("li");
    li.className = "flag-empty";
    li.textContent = "No positive signals found";
    gl.appendChild(li);
  }

  showResults();
}

function animateGauge(score) {
  var targetAngle = (score / 100) * 180 - 90;
  var group = document.getElementById("needleGroup");
  if (!group) return;
  var cur = -90;
  var steps = 50;
  var inc = (targetAngle - cur) / steps;
  var frame = 0;
  function tick() {
    cur += inc; frame++;
    group.setAttribute("transform", "rotate(" + cur + ", 80, 85)");
    if (frame < steps) requestAnimationFrame(tick);
    else group.setAttribute("transform", "rotate(" + targetAngle + ", 80, 85)");
  }
  setTimeout(function() { requestAnimationFrame(tick); }, 400);
}

function showIdle() {
  document.getElementById("idleState").classList.remove("d-none");
  document.getElementById("loadingState").classList.add("d-none");
  document.getElementById("resultsState").classList.add("d-none");
  document.getElementById("errorState").classList.add("d-none");
}
function showLoading() {
  document.getElementById("idleState").classList.add("d-none");
  document.getElementById("loadingState").classList.remove("d-none");
  document.getElementById("resultsState").classList.add("d-none");
  document.getElementById("errorState").classList.add("d-none");
}
function showResults() {
  document.getElementById("idleState").classList.add("d-none");
  document.getElementById("loadingState").classList.add("d-none");
  document.getElementById("resultsState").classList.remove("d-none");
  document.getElementById("errorState").classList.add("d-none");
}
function showError(msg) {
  document.getElementById("idleState").classList.add("d-none");
  document.getElementById("loadingState").classList.add("d-none");
  document.getElementById("resultsState").classList.add("d-none");
  document.getElementById("errorState").classList.remove("d-none");
  document.getElementById("errorMsg").textContent = msg;
}
function setLoading(on) {
  var btn = document.getElementById("analyzeBtn");
  var t = document.getElementById("btnText");
  var l = document.getElementById("btnLoader");
  btn.disabled = on;
  if (on) { t.classList.add("d-none"); l.classList.remove("d-none"); }
  else { t.classList.remove("d-none"); l.classList.add("d-none"); }
}