# from fastapi import FastAPI, Request
# import json
# from datetime import datetime
# import os


# app = FastAPI()

# os.makedirs("failures", exist_ok=True)

# @app.post("/ingest")
# async def ingest_failure(request: Request):
#     payload = await request.json()

#     timestamp = datetime.utcnow().isoformat()
#     file_path = f"failures/{timestamp}.json"

#     with open(file_path, "w") as f:
#         json.dump(payload, f, indent=2)

#     return {"status": "saved", "file": file_path}

from fastapi import FastAPI, Request
from analyzer.k8s_client import fetch_events
from analyzer.classifier import classify_failure
import json
from datetime import datetime
import os


app = FastAPI()

os.makedirs("failures", exist_ok=True)

@app.post("/ingest")
async def ingest_failure(request: Request):
    payload = await request.json()

    namespace = payload.get("namespace", "payments-prod")
    k8s_events = fetch_events(namespace)
    payload["k8s_events"] = k8s_events

    failure_type = classify_failure(
        payload.get("logs", ""),
        payload.get("k8s_events", [])
    )
    payload["failure_type"] = failure_type

    timestamp = datetime.utcnow().isoformat()
    with open(f"failures/{timestamp}.json", "w") as f:
        json.dump(payload, f, indent=2)

    return {"status": "saved"}

