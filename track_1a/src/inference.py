import os
import time
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("APERTUS_API_KEY"),
    base_url=os.getenv("APERTUS_BASE_URL")
)


def call_apertus(prompt):

    start = time.time()

    response = client.chat.completions.create(
        model=os.getenv("APERTUS_MODEL", "apertus-v1.5-70b"),
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    latency = time.time() - start

    return {
        "prompt": prompt,
        "response": response.choices[0].message.content,
        "latency": latency,
        "model": response.model
    }
