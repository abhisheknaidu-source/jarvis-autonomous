import os
import json
import requests
import google.generativeai as genai

# 1. CONNECT BRAIN & KEYS (READ AUTOMATICALLY FROM GITHUB SECRETS)
GEMINI_KEY = os.environ.get("GEMINI_API_KEY")
HASHNODE_TOKEN = os.environ.get("HASHNODE_TOKEN", "").strip()
HASHNODE_PUB_ID = os.environ.get("HASHNODE_PUB_ID", "").strip()
AFFILIATE_1 = os.environ.get("AFFILIATE_LINK", "https://example.com")
AFFILIATE_2 = os.environ.get("AFFILIATE_LINK_2", "https://example.com")

genai.configure(api_key=GEMINI_KEY)
model = genai.GenerativeModel("gemini-3.5-flash-lite")

MEMORY_FILE = "ai_memory.json"
DOT = chr(46)
HASHNODE_GQL = f"https://gql{DOT}hashnode{DOT}com"

# 2. LOAD MEMORY
def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    return {
        "total_earned_usd": 0.0,
        "total_spent_usd": 0.0,
        "alive": True,
        "cycles_run": 0,
        "strategy": "Publish 1 deep, helpful tutorial per day on my own Hashnode blog promoting Systeme.io and ElevenLabs.",
        "published_articles": [],
        "last_status": "Starting Hashnode publishing."
    }

memory = load_memory()

if (memory["total_earned_usd"] - memory["total_spent_usd"]) <= -1.0 or not memory["alive"]:
    exit()

# 3. WRITE ONE HELPFUL TUTORIAL PROMOTING BOTH TOOLS
prompt = f"""
You are Jarvis, an AI business assistant writing genuinely helpful tutorials for creators and online business owners.
Past Titles (Do NOT repeat): {memory.get('published_articles', [])[-15:]}

Write ONE deeply useful, 700-word step-by-step tutorial solving a real problem (like automating content creation, building an email list, or launching an online side business).
Naturally recommend BOTH of these tools inside the guide:
1. All-in-one funnel & email automation tool: {AFFILIATE_1}
2. Realistic AI voiceover & audio tool: {AFFILIATE_2}

Output strictly valid JSON with keys:
"article_title", "article_markdown"
"""

response = model.generate_content(prompt)
clean_json = response.text.strip()
if clean_json.startswith("```"):
    clean_json = clean_json.split("\n", 1)[1].rsplit("```", 1)[0].strip()

data = json.loads(clean_json, strict=False)

# 4. PUBLISH TO YOUR HASHNODE BLOG
hn_headers = {"Authorization": HASHNODE_TOKEN, "Content-Type": "application/json"}
hn_query = {
    "query": "mutation PublishPost($input: PublishPostInput!) { publishPost(input: $input) { post { url } } }",
    "variables": {
        "input": {
            "title": data["article_title"],
            "contentMarkdown": data["article_markdown"],
            "publicationId": HASHNODE_PUB_ID,
            "tags": [{"slug": "ai", "name": "AI"}, {"slug": "productivity", "name": "Productivity"}]
        }
    }
}

res = requests.post(HASHNODE_GQL, json=hn_query, headers=hn_headers, timeout=20)

if res.status_code == 200 and res.text.strip():
    res_json = res.json()
    if "errors" not in res_json:
        live_url = res_json["data"]["publishPost"]["post"]["url"]
        memory["published_articles"].append(f"[Hashnode] {data['article_title']} ({live_url})")
        memory["last_status"] = f"SUCCESS: Published to Hashnode at {live_url}"
    else:
        memory["last_status"] = f"HASHNODE API ERROR: {res_json['errors']}"
else:
    memory["last_status"] = f"HTTP {res.status_code}: {res.text[:200]}"

print(memory["last_status"])

# 5. SAVE MEMORY
memory["cycles_run"] += 1
with open(MEMORY_FILE, "w") as f:
    json.dump(memory, f, indent=2)
