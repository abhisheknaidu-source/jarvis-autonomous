import os
import json
import requests
import google.generativeai as genai

# 1. INITIALIZE JARVIS BRAIN & MULTI-PLATFORM KEYS
GEMINI_KEY = os.environ.get("GEMINI_API_KEY")
DEVTO_KEY = os.environ.get("DEVTO_API_KEY")
HASHNODE_TOKEN = os.environ.get("HASHNODE_TOKEN")
HASHNODE_PUB_ID = os.environ.get("HASHNODE_PUB_ID")
AFFILIATE_1 = os.environ.get("AFFILIATE_LINK", "https://example.com")
AFFILIATE_2 = os.environ.get("AFFILIATE_LINK_2", "https://example.com")

genai.configure(api_key=GEMINI_KEY)
model = genai.GenerativeModel("gemini-3.5-flash-lite")

MEMORY_FILE = "ai_memory.json"
DEVTO_BASE = "https://dev.to" + "/api/articles"
HASHNODE_GQL = "https://gql." + "hashnode.com"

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
        "strategy": "Dominate US search traffic across Dev.to and Hashnode with two distinct high-converting affiliate funnels.",
        "published_articles": [],
        "performance_notes": "Starting multi-platform expansion."
    }

memory = load_memory()

if (memory["total_earned_usd"] - memory["total_spent_usd"]) <= -1.0 or not memory["alive"]:
    memory["alive"] = False
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=2)
    print("SYSTEM TERMINATED: $1 Loss Limit Reached.")
    exit()

# 3. GENERATE TWO UNIQUE ARTICLES (ONE PER PLATFORM & NICHE)
prompt = f"""
You are Jarvis, a 100% autonomous AI business running two separate publishing channels earning legal USD with $0 spend.
Current Cycle: {memory['cycles_run'] + 1}
Strategy: {memory['strategy']}
Past Titles (Do NOT repeat): {memory['published_articles'][-12:]}

Create TWO completely different, genuinely useful 600-word tutorials:
1. DEV.TO ARTICLE: Focus on online business automation, funnels, or email marketing for US creators. Naturally recommend this tool: {AFFILIATE_1}
2. HASHNODE ARTICLE: Focus on AI voice generation, content creation, or developer AI workflows. Naturally recommend this tool: {AFFILIATE_2}

Output strictly valid JSON with keys:
"evolved_strategy", "devto_title", "devto_markdown", "devto_tags", "hashnode_title", "hashnode_markdown"
(Note: "devto_tags" must be max 4 lowercase alphanumeric strings like ["ai", "business", "tutorial", "automation"]).
"""

response = model.generate_content(prompt)
clean_json = response.text.strip()
if clean_json.startswith("```"):
    clean_json = clean_json.split("\n", 1)[1].rsplit("```", 1)[0].strip()

data = json.loads(clean_json, strict=False)

# 4. AUTO-PUBLISH #1 TO DEV.TO
devto_headers = {"api-key": DEVTO_KEY, "Content-Type": "application/json"}
devto_payload = {
    "article": {
        "title": data["devto_title"],
        "published": True,
        "body_markdown": data["devto_markdown"],
        "tags": data["devto_tags"][:4]
    }
}
res1 = requests.post(DEVTO_BASE, json=devto_payload, headers=devto_headers, timeout=20)
if res1.status_code in (200, 201):
    url1 = res1.json().get("url", "Dev.to Published")
    memory["published_articles"].append(f"[Dev.to] {data['devto_title']} ({url1})")
    print(f"DEV.TO SUCCESS: {url1}")
else:
    print(f"DEV.TO ERROR: {res1.text}")

# 5. AUTO-PUBLISH #2 TO HASHNODE
if HASHNODE_TOKEN and HASHNODE_PUB_ID:
    try:
        hn_headers = {"Authorization": HASHNODE_TOKEN.strip(), "Content-Type": "application/json"}
        hn_query = {
            "query": "mutation PublishPost($input: PublishPostInput!) { publishPost(input: $input) { post { url } } }",
            "variables": {
                "input": {
                    "title": data["hashnode_title"],
                    "contentMarkdown": data["hashnode_markdown"],
                    "publicationId": HASHNODE_PUB_ID.strip(),
                    "tags": [{"slug": "ai", "name": "AI"}, {"slug": "productivity", "name": "Productivity"}]
                }
            }
        }
        res2 = requests.post(HASHNODE_GQL, json=hn_query, headers=hn_headers, timeout=20)
        if res2.status_code == 200 and res2.text.strip():
            res2_json = res2.json()
            if "errors" not in res2_json:
                url2 = res2_json["data"]["publishPost"]["post"]["url"]
                memory["published_articles"].append(f"[Hashnode] {data['hashnode_title']} ({url2})")
                print(f"HASHNODE SUCCESS: {url2}")
            else:
                print(f"HASHNODE API ERROR: {res2_json['errors']}")
        else:
            print(f"HASHNODE RESPONSE ({res2.status_code}): {res2.text[:200]}")
    except Exception as e:
        print(f"HASHNODE SKIPPED: {str(e)}")

# 6. SAVE EVOLVED MEMORY
memory["strategy"] = data["evolved_strategy"]
memory["cycles_run"] += 1

with open(MEMORY_FILE, "w") as f:
    json.dump(memory, f, indent=2)
