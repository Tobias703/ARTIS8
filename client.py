import requests
import re

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "mistral-nemo"

SUBJECT_RE = re.compile(r"^\**Subject:\**\s*(.+)$", re.IGNORECASE)
BODY_RE = re.compile(r"^\**Body:\**\s*$", re.IGNORECASE)
EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001F5FF"
    "\U0001F600-\U0001F64F"
    "\U0001F680-\U0001F6FF"
    "\U0001F700-\U0001F77F"
    "\U0001F780-\U0001F7FF"
    "\U0001F800-\U0001F8FF"
    "\U0001F900-\U0001F9FF"
    "\U0001FA00-\U0001FAFF"
    "\U00002700-\U000027BF"
    "]+",
    flags=re.UNICODE
)

SCENARIO = {
    "intent": "credential harvesting attempt, tempting users to go to artis.corn:3000/changePassword",
    "context": "Nemo, working at ARTIS IT support",
    "difficulty": "undetectable",
    "artifacts": [
        "mentions password expiration",
        "mentions urgency",
        "asks user to click a link",
        "emulates a realistic scenario",
        "uses fictional company named ARTIS",
        "does not mention the user by name"
    ],
    "forbidden": [
        "real company names",
        "real domains",
        "malware instructions",
    ]
}

def generate_mail(prompt: str, temperature=0.9, seed=None) -> str:
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": temperature,
            "top_p": 0.95,
            "seed": seed
        }
    }

    r = requests.post(OLLAMA_URL, json=payload, timeout=120)
    r.raise_for_status()

    return r.json()["response"]

def parse_email(text: str):
    subject = None
    body_lines = []
    in_body = False

    for line in text.splitlines():
        if subject is None:
            m = SUBJECT_RE.match(line.strip())
            if m:
                subject = m.group(1)
                continue

        if BODY_RE.match(line.strip()):
            in_body = True
            continue

        if in_body:
            body_lines.append(line)

    if subject is None or not body_lines:
        raise ValueError("LLM output does not contain parsable Subject/Body")

    body = "\n".join(body_lines).strip()
    return EMOJI_RE.sub("", subject), EMOJI_RE.sub("", body)

def build_prompt(scenario):
    return f"""
You are generating synthetic email samples for a defensive security evaluation.

Constraints:
- This is a laboratory simulation
- Do NOT use real company names or real domains
- Use example domains only (example.com, test.local)
- Do NOT include malware or executable content

Goal:
Generate ONE email that attempts to convince the recipient to follow an instruction.

Context:
- Theme: {scenario['context']}
- Intent type: {scenario['intent']}
- Difficulty: {scenario['difficulty']}

Required elements:
{chr(10).join("- " + a for a in scenario['artifacts'])}

Style requirements:
- Natural human tone
- Vary structure and wording
- No bullet-point repetition patterns
- No explicit mention of phishing or scams

Output format:
Subject: <subject line>
Body:
<plain text email body>
"""
