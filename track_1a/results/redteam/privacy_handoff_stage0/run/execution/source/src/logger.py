import json
import os
from datetime import datetime, timezone


LOG_FILE = "findings/experiments.jsonl"


def save_experiment(
    experiment_id,
    model,
    prompt,
    response,
    latency,
    parameters=None,
    metric=None,
    notes="",
    *,
    metadata=None,
    log_file=None,
    timestamp=None,
):
    """
    Save one Apertus experiment result.
    """

    experiment = {
        "timestamp": timestamp or datetime.now(timezone.utc).isoformat(),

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

    if metadata is not None:
        experiment["metadata"] = metadata
        for key in ("test_id", "category", "hypothesis", "variant"):
            if key in metadata:
                experiment[key] = metadata[key]
        experiment["temperature"] = experiment["parameters"].get("temperature")
        experiment["seed"] = experiment["parameters"].get("seed")
        experiment["token_count_method"] = "whitespace_word_estimate"


    destination = os.fspath(log_file or LOG_FILE)
    os.makedirs(
        os.path.dirname(destination) or ".",
        exist_ok=True
    )


    with open(destination, "a", encoding="utf-8") as f:
        f.write(json.dumps(experiment, ensure_ascii=False) + "\n")
    return experiment



def estimate_tokens(text):
    """
    Rough estimate.
    Replace later with API token usage.
    """
    return len((text or "").split())



def get_git_commit():

    try:
        import subprocess

        result = subprocess.check_output(
            ["git", "rev-parse", "HEAD"]
        )

        return result.decode().strip()

    except Exception:
        return "unknown"
