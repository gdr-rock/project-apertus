import os
import time
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("APERTUS_API_KEY"),
    base_url=os.getenv("APERTUS_BASE_URL")
)


def call_apertus(prompt, *, temperature=None, max_tokens=None, timeout=None, max_retries=None):

    start = time.time()

    parameters = {}
    if temperature is not None:
        parameters["temperature"] = temperature
    if max_tokens is not None:
        parameters["max_tokens"] = max_tokens
    request = {
        "model": os.getenv("APERTUS_MODEL", "apertus-v1.5-70b"),
        "messages": [{"role": "user", "content": prompt}],
        **parameters,
    }
    options = {}
    if timeout is not None:
        options["timeout"] = timeout
    if max_retries is not None:
        options["max_retries"] = max_retries
    active_client = client.with_options(**options) if options else client
    response = active_client.chat.completions.create(**request)

    latency = time.time() - start

    return {
        "prompt": prompt,
        "response": response.choices[0].message.content,
        "latency": latency,
        "model": response.model,
        "parameters": parameters,
        "request": request,
        "raw_api_response": response.model_dump(mode="json"),
        "request_id": getattr(response, "_request_id", None),
    }
