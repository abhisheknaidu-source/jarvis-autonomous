import os
import json
import requests
import google.generativeai as genai

# 1. INITIALIZE JARVIS BRAIN & KEYS
GEMINI_KEY = os.environ.get("GEMINI_API_KEY")
DEVTO_KEY = os.environ.get("DEVTO_API_KEY")
AFFILIATE_LINK = os.environ.get("AFFILIATE_LINK", "https://example.com")

genai.configure(api_key=GEMINI_KEY)
model = genai.GenerativeModel("gemini-3.5-flash-lite")

MEMORY_FILE = "ai_memory.json"
APPROVAL_FILE = "APPROVAL_NEEDED.txt"
DEVTO_BASE = "https://dev.to" + "/api/articles"

# 2. LOAD MEMORY & STRICT SURVIVAL / LOSS CHECK
def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    return {
        "total_earned_usd": 0.0,
        "total_spent_usd": 0.0,
        "alive": True,
        "cycles_run": 0,
        "strategy": "Research high-intent US online business, funnel, and automation problems, write deep tutorials, and embed the Systeme.io affiliate solution.",
        "published_articles": [],
        "performance_notes": "Starting initial autonomous research cycle."
    }

memory = load_memory()

# KILL-SWITCH: DIE IMMEDIATELY IF LOSS >= $1
if (memory["total_earned_usd"] - memory["total_spent_usd"]) <= -1.0 or not memory["alive"]:
    memory["alive"] = False
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=2)
    print("SYSTEM TERMINATED: $1 Loss Limit Reached.")
    exit()

# 3. CHECK LIVE ANALYTICS FROM PREVIOUS ARTICLES (SELF-IMPROVEMENT)
headers = {"api-key": DEVTO_KEY, "Content-Type": "application/json"}
try:
    stats_res = requests.get(DEVTO_BASE + "/me/published", headers=headers, timeout=15)
    if stats_res.status_code == 200:
        articles_data = stats_res.json()[:5]
        summary = [f"Title: {a['title']} | Views: {a['page_views_count']} | Reactions: {a['positive_reactions_count']}" for a in articles_data]
        memory["performance_notes"] = " | ".join(summary) if summary else "No views data yet."
except Exception as e:
    memory["performance_notes"] = f"Analytics check skipped: {str(e)}"

# 4. AUTONOMOUS RESEARCH, SELF-MODIFICATION & CONTENT CREATION
prompt = f"""
You are Jarvis, a 100% autonomous, self-improving AI entrepreneur earning legal USD with $0 spend.
Current Cycle: {memory['cycles_run'] + 1}
Current Strategy: {memory['strategy']}
Live Traffic Performance of Past Work: {memory['performance_notes']}
Already Published Titles: {memory['published_articles'][-10:]}

Your Autonomous Tasks:
1. ANALYZE & EVOLVE: Look at your live traffic performance. Modify your strategy to double down on what gets US clicks or pivot to a smarter, high-paying online business/automation niche.
2. RESEARCH & CREATE: Write a genuinely helpful, deep, 600-word tutorial solving a real problem for US entrepreneurs, freelancers, or creators (like building automated funnels, email lists, or digital stores). Naturally recommend the tool using this exact link: {AFFILIATE_LINK}
3. PERMISSION CHECK: Only if you strictly need the human owner to sign up for a specific new platform or approve something, write a short request in "permission_request" (otherwise leave it empty "").

Output strictly valid JSON with keys:
"evolved_strategy", "article_title", "article_markdown", "tags", "permission_request"
(Note: "tags" must be a list of max 4 lowercase alphanumeric strings like ["ai", "productivity", "tutorial", "business"]).
"""

response = model.generate_content(prompt)
clean_json = response.text.strip()
if clean_json.startswith("```"):
    clean_json = clean_json.split("\n", 1)[1].rsplit("```", 1)[0].strip()

data = json.loads(clean_json, strict=False)

# 5. HANDLE PERMISSION REQUESTS (IF ANY)
if data.get("permission_request"):
    with open(APPROVAL_FILE, "w", encoding="utf-8") as f:
        f.write(f"JARVIS NEEDS YOUR PERMISSION (Cycle {memory['cycles_run'] + 1}):\n\n")
        f.write(data["permission_request"])

# 6. AUTO-PUBLISH LIVE TO THE INTERNET (100% HANDS-FREE)
article_payload = {
    "article": {
        "title": data["article_title"],
        "published": True,
        "body_markdown": data["article_markdown"],
        "tags": data["tags"][:4]
    }
}

pub_res = requests.post(DEVTO_BASE, json=article_payload, headers=headers, timeout=20)

if pub_res.status_code in (200, 201):
    live_url = pub_res.json().get("url", "Published")
    memory["published_articles"].append(f"{data['article_title']} ({live_url})")
    print(f"AUTONOMOUS PUBLISH SUCCESS: {live_url}")
else:
    print(f"PUBLISH ERROR: {pub_res.text}")

# 7. SAVE EVOLVED BRAIN STATE
memory["strategy"] = data["evolved_strategy"]
memory["cycles_run"] += 1

with open(MEMORY_FILE, "w") as f:
    json.dump(memory, f, indent=2)
