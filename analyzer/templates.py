TEMPLATES = {
    "RESOURCE_EXHAUSTION": {
        "title": "Container resource exhaustion",
        "goal": "Stabilize the container by resolving memory or CPU exhaustion.",
        "checklist": [
            "Inspect container logs for OOM or allocation errors",
            "Check current memory and CPU limits",
            "Identify memory-intensive operations during startup"
        ],
        "fix_guidance": [
            "Increase container memory limits if they are too low",
            "Reduce memory usage in the application if possible"
        ],
        "retry_policy": "Retry only after resource limits are updated"
    },

    "IMAGE_PULL_FAILURE": {
        "title": "Container image pull failure",
        "goal": "Ensure the container image can be pulled successfully.",
        "checklist": [
            "Verify image name and tag",
            "Check registry credentials",
            "Ensure cluster has network access to registry"
        ],
        "fix_guidance": [
            "Fix image reference or credentials",
            "Retry deployment after validation"
        ],
        "retry_policy": "Retry after image pull issue is resolved"
    }
}
