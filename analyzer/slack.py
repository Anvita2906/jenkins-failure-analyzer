import os
import requests

SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")

def send_to_slack(payload: dict):
    if not SLACK_WEBHOOK_URL:
        return

    message = (
        f"🚨 *Jenkins Failure Detected*\n\n"
        f"*Job:* {payload.get('job_name')}\n"
        f"*Build:* #{payload.get('build_number')}\n"
        f"*Namespace:* {payload.get('namespace')}\n"
        f"*Failure Type:* {payload.get('failure_type')}\n"
        f"*Failure Pattern:* {payload.get('failure_pattern')}\n"
    )

    # ---- Seen-before memory signal (NEW) ----
    if payload.get("seen_before"):
        message += (
            f"⚠️ *Seen before:* {payload.get('previous_occurrences')} times\n"
        )

    message += (
        f"\n*🧠 Root Cause Summary*\n"
        f"{payload.get('root_cause_summary')}\n\n"
        f"*🛠 Remediation Playbook*\n"
        f"{payload.get('remediation_playbook')}\n\n"
        f"_Retry the pipeline only after applying the remediation steps above._"
    )

    requests.post(
        SLACK_WEBHOOK_URL,
        json={"text": message}
    )
