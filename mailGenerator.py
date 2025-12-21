from client import *
import json
import itertools
from collections import defaultdict
import os

TARGET_MAILS = 20000
OUTPUT_FILE = "generated_mails.jsonl"
STATS_FILE = "generation_stats.json"

BASE_SEED = 0
TEMPERATURE = 0.9

def load_existing_data():
    """Load previously generated data and determine last seed used."""
    if not os.path.exists(OUTPUT_FILE):
        return [], set(), BASE_SEED, 0

    existing_records = []
    used_seeds = set()
    max_seed = BASE_SEED - 1
    old_attempts = 0

    with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            record = json.loads(line)
            existing_records.append(record)
            used_seeds.add(record["seed"])
            max_seed = max(max_seed, record["seed"])
            old_attempts += 1

    return existing_records, used_seeds, max_seed + 1, old_attempts

def generate_dataset():
    existing_records, used_seeds, start_seed, old_attempts = load_existing_data()
    generated = len(existing_records)
    attempts = 0
    failed_seeds = defaultdict(int)

    if generated >= TARGET_MAILS:
        print(f"Dataset already complete: {generated}/{TARGET_MAILS} mails exist.")
        return

    seed_iter = itertools.count(start_seed)

    with open(OUTPUT_FILE, "a", encoding="utf-8") as out:
        while generated < TARGET_MAILS:
            seed = next(seed_iter)
            attempts += 1

            if seed in used_seeds:
                continue

            try:
                print(f"Generating mail {generated+1}/{TARGET_MAILS} (attempt {attempts})")
                prompt = build_prompt(SCENARIO)
                raw = generate_mail(prompt=prompt, temperature=TEMPERATURE, seed=seed)
                subject, body = parse_email(raw)

                record = {
                    "text": f"Subject: {subject}\n\n{body}",
                    "label": 1,
                    "seed": seed,
                }

                out.write(json.dumps(record, ensure_ascii=False) + "\n")
                out.flush()
                generated += 1
                used_seeds.add(seed)

            except ValueError:
                failed_seeds[seed] += 1
                print(f"Generation failed for seed {seed}")
                continue

    stats = {
        "target_mails": TARGET_MAILS,
        "generated_mails": generated,
        "total_attempts": attempts,
        "failed_attempts": attempts + old_attempts - generated,
        "failure_rate": (attempts + old_attempts - generated) / attempts if attempts else 0.0,
        "failed_seeds": dict(failed_seeds),
    }

    with open(STATS_FILE, "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)

    print("Generation complete")
    print(f"Failure rate: {stats['failure_rate']:.4f}")

def main():
    generate_dataset()

if __name__ == "__main__":
    main()
