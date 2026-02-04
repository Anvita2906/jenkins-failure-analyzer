import json
import os
from hashlib import sha256

MEMORY_FILE = "failures/failure_memory.json"

def generate_signature(failure_type, failure_pattern, k8s_events):
    reasons = sorted({e.get("reason") for e in k8s_events})
    signature_raw = f"{failure_type}:{failure_pattern}:{','.join(reasons)}"
    return sha256(signature_raw.encode()).hexdigest()

def load_memory():
    if not os.path.exists(MEMORY_FILE):
        return {}
    with open(MEMORY_FILE, "r") as f:
        return json.load(f)

def save_memory(memory):
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=2)

def check_seen_before(signature):
    memory = load_memory()
    return memory.get(signature)

def record_failure(signature, summary):
    memory = load_memory()
    memory[signature] = {
        "count": memory.get(signature, {}).get("count", 0) + 1,
        "last_summary": summary
    }
    save_memory(memory)
