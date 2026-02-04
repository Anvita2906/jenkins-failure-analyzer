# Jenkins Failure Analyzer (Kubernetes-Aware)

## Overview

Jenkins pipeline failures are often noisy and difficult to triage, especially when Kubernetes infrastructure is involved. Jenkins usually reports *that* a pipeline failed, but not *why* it failed at the infrastructure level.

This project is a **Kubernetes-aware Jenkins failure analyzer** that:
- Collects Jenkins failure context
- Correlates it with live Kubernetes events
- Classifies the failure type
- Generates a clear root-cause explanation
- Produces a generic, actionable remediation playbook
- Sends the result directly to Slack

The goal is to reduce **time-to-diagnosis** and make Jenkins failures immediately actionable.

---

## Key Features

- **Real Jenkins → Kubernetes causality**  
  Jenkins failures are tied to actual Kubernetes runtime issues, not synthetic errors.

- **Kubernetes-aware analysis**  
  Kubernetes events (e.g., `BackOff`, `CrashLoopBackOff`) are used as first-class signals.

- **Deterministic failure classification**  
  Failures are classified as `infra`, `app`, or `config` using explicit rules.

- **Generic remediation playbooks**  
  Instead of hardcoded fixes, failures are mapped to generic remediation templates that work across services and environments.

- **LLM-assisted explanation (safe usage)**  
  AI is used only to *explain* failures and render remediation steps — not to make decisions.

- **Slack-first delivery**  
  Engineers receive concise, structured failure context where they already work.

---

## How It Works

1. A Jenkins pipeline fails during deployment  
2. Jenkins sends failure context (logs, metadata) to the analyzer  
3. The analyzer:
   - Fetches Kubernetes events for the affected namespace
   - Classifies the failure type
   - Detects a generic failure pattern
   - Generates a root-cause explanation
   - Builds a remediation playbook  
4. The final output is sent to Slack

---

## Architecture

┌────────────┐
│  Jenkins   │
│ Pipeline   │
└─────┬──────┘
      │  Failure (logs + metadata)
      ▼
┌────────────────────────┐
│  Analyzer API (FastAPI)│
└─────────┬──────────────┘
          │
          ▼
┌────────────────────────┐
│ Kubernetes Event Fetch │
│ (API / kubectl)        │
└─────────┬──────────────┘
          │
          ▼
┌────────────────────────┐
│ Failure Classification │
│ (infra / app / config) │
└─────────┬──────────────┘
          │
          ▼
┌────────────────────────┐
│ Failure Pattern Detect │
│ (e.g. RESOURCE_EXHAUST)│
└─────────┬──────────────┘
          │
          ▼
┌────────────────────────┐
│ Root Cause Explanation │
│ (LLM, constrained)     │
└─────────┬──────────────┘
          │
          ▼
┌────────────────────────┐
│ Remediation Playbook   │
│ (generic templates)    │
└─────────┬──────────────┘
          │
          ▼
┌────────────────────────┐
│ Slack Notification     │
└────────────────────────┘


---

## Failure Classification Logic

| Signal | Interpretation |
|------|----------------|
| BackOff, CrashLoopBackOff, OOMKilled | Infrastructure failure |
| Permission / auth errors | Configuration failure |
| Test failures / stack traces | Application failure |

Kubernetes signals are always given higher priority than Jenkins setup logs.

---

## Remediation Playbooks

Instead of service-specific fixes, the system uses **generic remediation templates** such as:
- Container resource exhaustion
- Container crash loops
- Image pull failures
- Configuration or permission errors

Each playbook contains:
- Goal
- Diagnostic checklist
- Fix guidance
- Retry policy

Playbooks are rendered into human-readable steps using failure context.

---

## Example Slack Output

🚨 Jenkins Failure Detected

Job: Pipeline Script for Jenkins Analyzer Project
Build: #14
Namespace: payments-prod
Failure Type: infra
Failure Pattern: RESOURCE_EXHAUSTION

🧠 Root Cause Summary
The deployment failed because the containers repeatedly crashed and entered
a BackOff state due to memory exhaustion in Kubernetes.

🛠 Remediation Playbook
• Inspect container logs for OOM errors
• Check memory limits for affected pods
• Increase limits if required
• Redeploy and monitor pod stability

Retry the pipeline only after applying the remediation steps above.


---

## Tech Stack

- Jenkins – CI pipeline  
- Kubernetes – Runtime environment  
- FastAPI – Analyzer service  
- Python – Core logic  
- Slack Webhooks – Notifications  
- LLM (OpenAI) – Explanation rendering (constrained usage)

---

## Why This Design

- Avoids AI hallucinations by enforcing deterministic logic first  
- Uses Kubernetes as the source of truth for runtime failures  
- Produces actionable output instead of raw logs  
- Mirrors real SRE and DevOps debugging workflows  

---

## Future Extensions (Optional)

- Failure similarity detection (“seen this before?”)
- Retry recommendation signals
- PR comment integration
- Metrics and trend analysis

---

## Summary

This project demonstrates how to combine CI signals, Kubernetes runtime data, and safe AI usage to build a **practical DevOps productivity tool** that reduces debugging time and improves incident response.
