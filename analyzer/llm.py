
from openai import OpenAI

client = OpenAI()  # uses OPENAI_API_KEY from env

def explain_failure(prompt: str) -> str:
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0
    )
    return response.choices[0].message.content


def build_prompt(failure_type, logs, k8s_events):
    return f"""
        You are a senior DevOps engineer.

        Failure type: {failure_type}

        Kubernetes event interpretation rules:
        - BackOff / CrashLoopBackOff means the container started but crashed repeatedly.
        - OOMKilled means the container exceeded memory limits.
        - ImagePullBackOff means image could not be pulled.

        Kubernetes events:
        {k8s_events}

        Jenkins logs (truncated):
        {logs[:800]}

        Explain:
        1. Why the pipeline failed
        2. What exactly broke in Kubernetes (be specific)
        3. One concrete fix (do not list multiple possibilities)

        If BackOff is present together with memory stress or restarts, assume memory exhaustion unless evidence suggests otherwise.
        Do NOT speculate beyond the given data.
    """

def render_playbook(template: dict, context: dict) -> str:
    prompt = f"""
            You are a senior Site Reliability Engineer.

            Using the remediation template below, generate a clear, actionable
            remediation guide specific to the failure context.

            Template:
            {template}

            Failure Context:
            {context}

            Rules:
            - Do NOT treat Jenkins tool selection warnings as failure causes
            - Focus on deployment and runtime failures
            - Prefer Kubernetes signals over Jenkins setup logs
            - Do NOT invent new steps
            - Do NOT add hardcoded values
            - Keep instructions generic but contextual
            - Be concise and practical
        """

    return explain_failure(prompt)

