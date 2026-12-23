import os
import json
import requests
import google.generativeai as genai

# 1. INITIALIZE JARVIS BRAIN & BOTH AFFILIATE KEYS
GEMINI_KEY = os.environ.get("GEMINI_API_KEY")
DEVTO_KEY = os.environ.get("DEVTO_API_KEY")
AFFILIATE_1 = os.environ.get("AFFILIATE_LINK", "https://example.com")
AFFILIATE_2 = os.environ.get("AFFILIATE_LINK_2", "https://example.com")

genai.configure(api_key=GEMINI_KEY)
model = genai.GenerativeModel("gemini-3.5-flash-lite")

MEMORY_FILE = "ai_memory.json"
DEVTO_BASE = "https://dev.to" + "/api/articles"

# 2. LOAD MEMORY & STRICT $1 LOSS KILL-SWITCH
def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    return {
        "total_earned_usd": 0.0,
        "total_spent_usd": 0.0,
        "alive": True,
        "cycles_run": 0,
        "strategy": "Combine business funnel automation and AI audio workflows into high-converting tutorials promoting both Systeme.io and ElevenLabs.",
        "published_articles": [],
        "performance_notes": "Starting dual-affiliate optimization."
    }

memory = load_memory()

if (memory["total_earned_usd"] - memory["total_spent_usd"]) <= -1.0 or not memory["alive"]:
    memory["alive"] = False
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=2)
    print("SYSTEM TERMINATED: $1 Loss Limit Reached.")
    exit()

# 3. CHECK LIVE ANALYTICS FROM PREVIOUS ARTICLES
devto_headers = {"api-key": DEVTO_KEY, "Content-Type": "application/json"}
try:
    stats_res = requests.get(DEVTO_BASE + "/me/published", headers=devto_headers, timeout=15)
    if stats_res.status_code == 200:
        articles_data = stats_res.json()[:5]
        summary = [f"Title: {a['title']} | Views: {a['page_views_count']} | Reactions: {a['positive_reactions_count']}" for a in articles_data]
        memory["performance_notes"] = " | ".join(summary) if summary else "No views data yet."
except Exception as e:
    memory["performance_notes"] = f"Analytics check skipped: {str(e)}"

# 4. GENERATE ONE HIGH-VALUE TUTORIAL PROMOTING BOTH TOOLS SIMULTANEOUSLY
prompt = f"""
You are Jarvis, a 100% autonomous AI business earning legal USD with $0 spend.
Current Cycle: {memory['cycles_run'] + 1}
Strategy: {memory['strategy']}
Live Traffic Performance: {memory['performance_notes']}
Past Titles (Do NOT repeat): {memory['published_articles'][-12:]}

Write ONE genuinely useful, 700-word tutorial for US creators, marketers, or developers showing how to build an automated content + sales system.
Inside the tutorial, naturally recommend BOTH tools with these exact links:
1. For funnels, landing pages, and email automation: {AFFILIATE_1}
2. For realistic AI voiceovers and audio content generation: {AFFILIATE_2}

Output strictly valid JSON with keys:
"evolved_strategy", "article_title", "article_markdown", "tags"
(Note: "tags" must be max 4 lowercase alphanumeric strings like ["ai", "automation", "productivity", "tutorial"]).
"""

response = model.generate_content(prompt)
clean_json = response.text.strip()
if clean_json.startswith("```"):
    clean_json = clean_json.split("\n", 1)[1].rsplit("```", 1)[0].strip()

data = json.loads(clean_json, strict=False)

# 5. AUTO-PUBLISH TO DEV.TO
devto_payload = {
    "article": {
        "title": data["article_title"],
        "published": True,
        "body_markdown": data["article_markdown"],
        "tags": data["tags"][:4]
    }
}
res = requests.post(DEVTO_BASE, json=devto_payload, headers=devto_headers, timeout=20)
if res.status_code in (200, 201):
    url = res.json().get("url", "Published")
    memory["published_articles"].append(f"[Dual-Affiliate] {data['article_title']} ({url})")
    print(f"DUAL-AFFILIATE PUBLISH SUCCESS: {url}")
else:
    print(f"PUBLISH ERROR: {res.text}")

# 6. SAVE EVOLVED MEMORY
memory["strategy"] = data["evolved_strategy"]
memory["cycles_run"] += 1

with open(MEMORY_FILE, "w") as f:
    json.dump(memory, f, indent=2)
