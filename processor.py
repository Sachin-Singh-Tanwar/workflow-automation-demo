import re
from datetime import datetime, timezone

RULES = [
    {"cat": "Web Scraping", "keys": ["scrape","scraper","scraping","crawl","extract","csv","json","price"]},
    {"cat": "Workflow Automation", "keys": ["automation","automate","workflow","integration","zapier","webhook","pipeline","bot"]},
    {"cat": "Dashboard / Analytics", "keys": ["dashboard","analytics","chart","report","kpi","metrics","visualization"]},
    {"cat": "Web App Development", "keys": ["web app","website","landing page","frontend","backend","api","crud","booking","portal"]},
    {"cat": "Bug Fix / Support", "keys": ["bug","fix","error","broken","issue","not working","debug","crash"]},
]

def _pick_category(text):
    t = text.lower()
    best = ("General Inquiry", 0)
    for r in RULES:
        score = sum(1 for k in r["keys"] if k in t)
        if score > best[1]: best = (r["cat"], score)
    return best[0]

def _pick_priority(text):
    t = text.lower(); score = 0
    if re.search(r"\b(urgent|asap|today|tomorrow|this week|immediately|deadline)\b", t): score += 2
    if re.search(r"(\$|₹|usd|inr|budget|price)", t): score += 1
    if re.search(r"\b(broken|down|not working|critical|error|crash)\b", t): score += 2
    if re.search(r"\b(no rush|later|someday|exploring)\b", t): score -= 1
    return "High" if score >= 3 else "Medium" if score >= 1 else "Low"

def _tags(text, category):
    t = text.lower(); tags = {category}
    for k in ["csv","json","dashboard","api","scraper","automation","website","bug","urgent","demo","budget","deadline","booking"]:
        if k in t: tags.add(k.title() if k != "api" else "API")
    if re.search(r"\b(urgent|asap|today|this week)\b", t): tags.add("Urgent")
    return list(tags)[:7]

def _summary(text):
    clean = re.sub(r"\s+", " ", text).strip()
    if not clean: return ""
    parts = re.split(r"(?<=[.!?])\s+", clean)
    first = parts[0] if parts else clean
    return first[:180] + ("..." if len(first) > 180 else "")

def _actions(category, priority, text):
    t = text.lower(); actions = ["Review scope and confirm deliverables."]
    if re.search(r"(\$|₹|usd|inr|budget)", t): actions.append("Confirm budget and pricing model (fixed/milestone).")
    else: actions.append("Ask for budget range and target timeline.")
    if re.search(r"\b(urgent|asap|today|this week|deadline)\b", t): actions.append("Propose realistic delivery plan for urgent timeline.")
    if "Scraping" in category: actions.append("Confirm source is public/allowed and required output format (CSV/JSON).")
    if "Dashboard" in category: actions.append("Confirm KPIs, filters, and chart/table views.")
    if "Automation" in category: actions.append("Map trigger → processing → output workflow before build.")
    if "Web App" in category: actions.append("Confirm core screens, user roles, and CRUD scope.")
    if "Bug Fix" in category: actions.append("Request reproduction steps, logs, and environment.")
    if priority == "High": actions.append("Prioritize response and send first action plan.")
    return actions[:6]

def process_payload(payload, source_file=""):
    message = (payload.get("message") or payload.get("text") or payload.get("body") or "").strip()
    name = (payload.get("name") or payload.get("from") or "Unknown").strip()
    email = (payload.get("email") or "").strip()
    if not message:
        raise ValueError("Missing message/text/body field")
    category = _pick_category(message)
    priority = _pick_priority(message)
    record = {
        "id": datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S%f"),
        "processed_at": datetime.now(timezone.utc).isoformat(),
        "source_file": source_file,
        "name": name,
        "email": email,
        "category": category,
        "priority": priority,
        "summary": _summary(message),
        "tags": _tags(message, category),
        "next_actions": _actions(category, priority, message),
        "message": message,
    }
    return record
