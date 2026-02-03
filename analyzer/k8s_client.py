from kubernetes import client, config
from datetime import datetime, timedelta

config.load_kube_config()

core = client.CoreV1Api()

def fetch_events(namespace, since_minutes=10):
    events = core.list_namespaced_event(namespace)
    cutoff = datetime.utcnow() - timedelta(minutes=since_minutes)

    relevant = []
    for e in events.items:
        if e.last_timestamp and e.last_timestamp.replace(tzinfo=None) > cutoff:
            relevant.append({
                "message": e.message,
                "reason": e.reason,
                "type": e.type,
                "involved_object": e.involved_object.name
            })

    return relevant
