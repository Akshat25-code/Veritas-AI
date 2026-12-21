import os
from agents.detective import DetectiveAgent
from agents.skeptic import SkepticAgent
from agents.judge import JudgeAgent
from dotenv import load_dotenv

load_dotenv()

def test_pipeline():
    print("🚀 Starting Tattvya AI Test Pipeline...")
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("⚠️  Warning: GEMINI_API_KEY not found in environment variables.")
        print("Please set it in .env or export it.")
        # We can't fully test without a key, but we can test the Detective.
    
    # 1. Detective
    detective = DetectiveAgent()
    query = "Is dark chocolate healthy?"
    print(f"\n🔎 Step 1: Detective searching for '{query}'...")
    detective_report = detective.run(query)
    print(f"--- Detective Report ---\n{detective_report[:200]}...\n------------------------")
    
    if not api_key:
        print("🛑 Stopping test early due to missing API Key.")
        return

    # 2. Skeptic
    skeptic = SkepticAgent(api_key)
    print("\n🤨 Step 2: Skeptic analyzing...")
    skeptic_critique = skeptic.run(detective_report)
    print(f"--- Skeptic Critique ---\n{skeptic_critique[:200]}...\n------------------------")

    # 3. Judge
    judge = JudgeAgent(api_key)
    print("\n⚖️ Step 3: Judge deliberating...")
    final_verdict = judge.run(query, detective_report, skeptic_critique)
    print(f"--- Final Verdict ---\n{final_verdict[:200]}...\n---------------------")

if __name__ == "__main__":
    test_pipeline()
