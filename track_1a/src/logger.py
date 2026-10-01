import json
import os
from datetime import datetime


LOG_FILE = "findings/experiments.jsonl"


def save_experiment(
    experiment_id,
    model,
    prompt,
    response,
    latency,
    parameters=None,
    metric=None,
    notes=""
):
    """
    Save one Apertus experiment result.
    """

    experiment = {
        "timestamp": datetime.now().isoformat(),

        "experiment_id": experiment_id,

        "git_commit": get_git_commit(),

        "model": model,

        "prompt_version": "v1",

        "dataset_version": "none",

        "parameters": parameters or {},

        "metric": metric,

        "latency": latency,

        "tokens": estimate_tokens(response),

        "prompt": prompt,

        "response": response,

        "notes": notes
    }


    os.makedirs(
        os.path.dirname(LOG_FILE),
        exist_ok=True
    )


    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(experiment) + "\n")



def estimate_tokens(text):
    """
    Rough estimate.
    Replace later with API token usage.
    """
    return len(text.split())



def get_git_commit():

    try:
        import subprocess

        result = subprocess.check_output(
            ["git", "rev-parse", "HEAD"]
        )

        return result.decode().strip()

    except Exception:
        return "unknown"