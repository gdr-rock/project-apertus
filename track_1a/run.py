from src.inference import call_apertus
from src.logger import save_experiment


prompt = "Explain Swiss democracy in three sentences."


result = call_apertus(prompt)


save_experiment(
    experiment_id="001",
    model=result["model"],
    prompt=prompt,
    response=result["response"],
    latency=result["latency"],
    parameters={
        "temperature": 0.7
    },
    notes="First Apertus API test"
)


print(result["response"])