import os
import sys
import time
import pandas as pd

# Add project root to path
sys.path.append(os.getcwd())

from backend.rag_engine import generate_response

# Mock questions for evaluation
QUESTIONS = [
    "What is the annual leave policy?",
    "How many sick leave days do I get?",
    "Can I work from home?",
    "What is the code of conduct?",
    "Who should I contact for harassment issues?"
]

MODELS = ["gemini-pro", "gemini-1.5-flash"]
TEMPERATURES = [0.1, 0.7]

def run_evaluation():
    results = []
    
    print("Starting Evaluation...")
    
    if "GOOGLE_API_KEY" not in os.environ:
        print("Skipping evaluation due to missing API Key.")
        return

    for model in MODELS:
        for temp in TEMPERATURES:
            print(f"Testing Model: {model}, Temp: {temp}")
            for q in QUESTIONS:
                start_time = time.time()
                try:
                    response = generate_response(q, model_name=model, temperature=temp)
                    end_time = time.time()
                    
                    latency = end_time - start_time
                    answer_length = len(response['result'])
                    
                    results.append({
                        "Model": model,
                        "Temperature": temp,
                        "Question": q,
                        "Latency (s)": round(latency, 2),
                        "Answer Length": answer_length,
                        "Status": "Success"
                    })
                except Exception as e:
                    results.append({
                        "Model": model,
                        "Temperature": temp,
                        "Question": q,
                        "Latency (s)": 0,
                        "Answer Length": 0,
                        "Status": f"Failed: {e}"
                    })

    # Save results to CSV
    df = pd.DataFrame(results)
    df.to_csv("evaluation_results.csv", index=False)
    print("Evaluation complete. Results saved to evaluation_results.csv")
    print(df.groupby(["Model", "Temperature"])[["Latency (s)", "Answer Length"]].mean())

if __name__ == "__main__":
    run_evaluation()
