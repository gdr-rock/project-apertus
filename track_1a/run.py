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
    parameters=result["parameters"],
    metadata={"request": result["request"], "raw_api_response": result["raw_api_response"]},
    notes="First Apertus API test"
)


print(result["response"])
