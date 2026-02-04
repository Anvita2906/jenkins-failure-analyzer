from fastapi import FastAPI, Request
import json
from datetime import datetime
import os

from analyzer.k8s_client import fetch_events
from analyzer.classifier import classify_failure
from analyzer.llm import build_prompt, explain_failure
from analyzer.slack import send_to_slack
from analyzer.patterns import detect_failure_pattern
from analyzer.templates import TEMPLATES
from analyzer.llm import render_playbook
from analyzer.memory import (
    generate_signature,
    check_seen_before,
    record_failure
)

app = FastAPI()

os.makedirs("failures", exist_ok=True)

@app.post("/ingest")
async def ingest_failure(request: Request):
    # 1. Receive Jenkins payload
    payload = await request.json()

    # 2. Fetch Kubernetes events
    namespace = payload.get("namespace", "payments-prod")
    k8s_events = fetch_events(namespace)
    payload["k8s_events"] = k8s_events

    # 3. Classify failure
    failure_type = classify_failure(
        payload.get("logs", ""),
        k8s_events
    )
    payload["failure_type"] = failure_type

    # 4. Creating the Remediation Playbooks
    pattern = detect_failure_pattern(
        payload["failure_type"],
        payload["k8s_events"],
        payload.get("logs", "")
    )

    payload["failure_pattern"] = pattern
    template = TEMPLATES.get(pattern)

    if template:
        context = {
            "job": payload.get("job_name"),
            "namespace": payload.get("namespace"),
            "pods": [e.get("involved_object") for e in payload["k8s_events"]],
            "failure_type": payload["failure_type"]
        }

        remediation = render_playbook(template, context)
        payload["remediation_playbook"] = remediation

    # 5. Build prompt for LLM
    prompt = build_prompt(
        failure_type,
        payload.get("logs", ""),
        k8s_events
    )

    # 6. Get LLM explanation
    root_cause = explain_failure(prompt)
    payload["root_cause_summary"] = root_cause

    # 7. Store and lookup memory
    signature = generate_signature(
        payload["failure_type"],
        payload["failure_pattern"],
        payload["k8s_events"]
    )

    seen = check_seen_before(signature)

    if seen:
        payload["seen_before"] = True
        payload["previous_occurrences"] = seen["count"]
    else:
        payload["seen_before"] = False
        payload["previous_occurrences"] = 0

    record_failure(signature, payload["root_cause_summary"])

    # 8. Save enriched failure record
    timestamp = datetime.utcnow().isoformat()
    with open(f"failures/{timestamp}.json", "w") as f:
        json.dump(payload, f, indent=2)
    
    # 9. Slack Integration using incoming webhook
    send_to_slack(payload)

    return {"status": "saved"}

