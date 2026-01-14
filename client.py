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
    "\U00002600-\U000026FF"
    "\U00002700-\U000027BF"
    "\U0000FE00-\U0000FE0F"
    "]+",
    flags=re.UNICODE
)

SCENARIO = {
    "intent": "credential harvesting attempt, tempting users to go to https://artisphishingwebsite-production-e45b.up.railway.app/changePassword",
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
    pattern = re.compile(r'\[([^\]]+)\]\(([^)]+)\)')
    text = pattern.sub(r'\2', text)
    
    subject = None
    body_lines = []

    lines = text.splitlines()
    subject_line_idx = None
    body_start_idx = None

    # Pass 1: find subject
    for i, line in enumerate(lines):
        m = SUBJECT_RE.match(line.strip())
        if m:
            subject = m.group(1)
            subject_line_idx = i
            break

    if subject is None or subject_line_idx is None:
        raise ValueError("No subject found")

    # Pass 2: look for explicit Body:
    for i in range(subject_line_idx + 1, len(lines)):
        if BODY_RE.match(lines[i].strip()):
            body_start_idx = i + 1
            break

    if body_start_idx is not None:
        # Standard case: explicit Body:
        body_lines = lines[body_start_idx:]
    else:
        # Fallback case: body starts after subject
        body_lines = lines[subject_line_idx + 1:]

    # Normalize body
    body = "\n".join(body_lines).strip()

    if not body:
        raise ValueError("Empty body after parsing")

    return (
        EMOJI_RE.sub("", subject).strip(),
        EMOJI_RE.sub("", body).strip(),
    )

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
