def classify_failure(logs: str, k8s_events: list) -> str:
    infra_reasons = {
        "OOMKilled",
        "CrashLoopBackOff",
        "BackOff",
        "ImagePullBackOff",
        "NodeNotReady"
    }

    for event in k8s_events:
        if event.get("reason") in infra_reasons:
            return "infra"

    config_keywords = [
        "permission denied",
        "forbidden",
        "unauthorized",
        "invalid value"
    ]

    lower_logs = logs.lower()
    for keyword in config_keywords:
        if keyword in lower_logs:
            return "config"

    return "app"
