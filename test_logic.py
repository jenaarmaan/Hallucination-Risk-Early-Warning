from hallucination_engine import HallucinationEngine

def test_engine():
    engine = HallucinationEngine()
    
    reference = "The Eiffel Tower is located in Paris, France. It was completed in 1889 for the World's Fair."
    ai_response = "The Eiffel Tower is in Berlin and was built in 1920. It is made of iron."
    
    print("Extracting claims...")
    claims = engine.extract_claims(ai_response)
    print(f"Claims: {claims}")
    
    print("Analyzing claims...")
    results = engine.analyze_claims(claims, reference)
    
    for res in results:
        print(f"Claim: {res['claim']}")
        print(f"Label: {res['label']} ({res['confidence']})")
        print(f"Risk: {res['risk_score']}%")
        print("-" * 20)
    
    rewrite = engine.suggest_rewrite(results)
    print(f"Suggested Rewrite: {rewrite}")

if __name__ == "__main__":
    test_engine()
