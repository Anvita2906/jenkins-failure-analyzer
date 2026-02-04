def detect_failure_pattern(failure_type: str, k8s_events: list, logs: str) -> str:
    reasons = {e.get("reason") for e in k8s_events}

    if "OOMKilled" in reasons or "BackOff" in reasons:
        return "RESOURCE_EXHAUSTION"

    if "ImagePullBackOff" in reasons:
        return "IMAGE_PULL_FAILURE"

    if "CrashLoopBackOff" in reasons:
        return "CONTAINER_CRASH_LOOP"

    if "permission denied" in logs.lower():
        return "CONFIG_PERMISSION_ERROR"

    return "UNKNOWN"
