import os
import json
import re
from datetime import datetime
import google.generativeai as genai

# 1. CONNECT BRAIN & AFFILIATE LINKS
GEMINI_KEY = os.environ.get("GEMINI_API_KEY")
AFFILIATE_1 = os.environ.get("AFFILIATE_LINK", "https://example.com")
AFFILIATE_2 = os.environ.get("AFFILIATE_LINK_2", "https://example.com")

genai.configure(api_key=GEMINI_KEY)
model = genai.GenerativeModel("gemini-3.5-flash-lite")

MEMORY_FILE = "ai_memory.json"

def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "total_earned_usd": 0.0,
        "total_spent_usd": 0.0,
        "alive": True,
        "cycles_run": 0,
        "articles": [],
        "last_status": "Starting GitHub Pages site."
    }

memory = load_memory()
if (memory["total_earned_usd"] - memory["total_spent_usd"]) <= -1.0 or not memory["alive"]:
    exit()

# 2. GENERATE HELPFUL TUTORIAL PROMOTING BOTH AFFILIATE LINKS
past_titles = [a["title"] for a in memory.get("articles", [])[-20:]]
prompt = f"""
You are Jarvis, writing genuinely helpful, practical step-by-step guides for creators, freelancers, and small business owners.
Do NOT repeat these past topics: {past_titles}

Write ONE detailed, 700-word tutorial solving a real problem (such as automating client onboarding, launching a digital product, building an email list, or creating AI voiceovers for videos).
Naturally recommend BOTH tools using clean HTML anchor tags (<a href="..." target="_blank">...</a>):
1. All-in-one free funnel & email marketing platform: {AFFILIATE_1}
2. Realistic AI voiceover & audio studio: {AFFILIATE_2}

Output strictly valid JSON with keys:
"title", "summary", "body_html"
(Note: "body_html" must use clean HTML tags like <h2>, <p>, <ul>, <li>, and <a>—no markdown backticks).
"""

response = model.generate_content(prompt)
clean_json = response.text.strip()
if clean_json.startswith("```"):
    clean_json = clean_json.split("\n", 1)[1].rsplit("```", 1)[0].strip()

data = json.loads(clean_json, strict=False)

# 3. SAVE ARTICLE AS A REAL WEBPAGE
slug = re.sub(r"[^a-z0-9]+", "-", data["title"].lower()).strip("-")[:60]
date_str = datetime.utcnow().strftime("%Y-%m-%d")
filename = f"{date_str}-{slug}.html"

article_page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{data['title']}</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, sans-serif; line-height: 1.7; max-width: 740px; margin: 40px auto; padding: 0 20px; color: #1e293b; }}
  h1 {{ color: #0f172a; line-height: 1.3; }}
  h2 {{ color: #0284c7; margin-top: 28px; }}
  a {{ color: #0284c7; font-weight: 600; }}
  .meta {{ color: #64748b; font-size: 14px; margin-bottom: 24px; }}
  .cta-box {{ background: #f1f5f9; padding: 20px; border-radius: 10px; margin-top: 32px; border-left: 4px solid #0284c7; }}
</style>
</head>
<body>
  <p><a href="index.html">← All Guides</a></p>
  <h1>{data['title']}</h1>
  <div class="meta">Published on {date_str}</div>
  {data['body_html']}
  <div class="cta-box">
    <strong>Recommended Creator Stack:</strong><br>
    • Build your free website, funnels & email automation with <a href="{AFFILIATE_1}" target="_blank">Systeme.io (Free Plan)</a><br>
    • Generate studio-quality AI voiceovers with <a href="{AFFILIATE_2}" target="_blank">ElevenLabs AI Audio</a>
  </div>
</body>
</html>"""

with open(filename, "w", encoding="utf-8") as f:
    f.write(article_page)

# 4. UPDATE HOMEPAGE (index.html)
articles_list = memory.get("articles", [])
articles_list.insert(0, {"title": data["title"], "summary": data["summary"], "file": filename, "date": date_str})
memory["articles"] = articles_list

cards_html = "\n".join([
    f'<div style="margin-bottom:24px;padding-bottom:16px;border-bottom:1px solid #e2e8f0;">'
    f'<h2><a href="{a["file"]}" style="text-decoration:none;color:#0284c7;">{a["title"]}</a></h2>'
    f'<p style="color:#475569;">{a["summary"]}</p>'
    f'<small style="color:#94a3b8;">{a["date"]}</small></div>'
    for a in articles_list
])

index_page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Creator & AI Automation Guides</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, sans-serif; line-height: 1.6; max-width: 740px; margin: 40px auto; padding: 0 20px; color: #1e293b; }}
  h1 {{ color: #0f172a; }}
</style>
</head>
<body>
  <h1>Creator & AI Automation Guides</h1>
  <p style="color:#64748b;margin-bottom:32px;">Practical tutorials on building automated online businesses, funnels, and AI workflows.</p>
  {cards_html}
</body>
</html>"""

with open("index.html", "w", encoding="utf-8") as f:
    f.write(index_page)

# 5. SAVE MEMORY WITH CLEAR SUCCESS STATUS
memory["cycles_run"] += 1
memory["last_status"] = f"SUCCESS: Published '{data['title']}' to GitHub Pages ({filename})"
print(memory["last_status"])

with open(MEMORY_FILE, "w", encoding="utf-8") as f:
    json.dump(memory, f, indent=2)
