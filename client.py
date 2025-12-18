import requests
import json

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "mistral-nemo"

SCENARIO = {
    "intent": "credential harvesting attempt",
    "context": "ARTIS IT support",
    "difficulty": "undetectable",
    "artifacts": [
        "mentions password expiration",
        "mentions urgency",
        "asks user to click a link",
        "uses no emojis",
        "emulates a realistic scenario",
        "uses fictional company named ARTIS"
    ],
    "forbidden": [
        "real company names",
        "real domains",
        "malware instructions"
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

def parse_email(llm_output: str):
    lines = llm_output.splitlines()
    subject = lines[0].removeprefix("Subject:").strip()
    body = "\n".join(lines[2:]).strip()
    return subject, body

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
