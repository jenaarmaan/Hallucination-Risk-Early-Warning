import spacy
from transformers import pipeline
import torch

class HallucinationEngine:
    def __init__(self):
        # Load spaCy for sentence splitting
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except:
            # The bootstrap process will have installed it, but just in case
            import os
            os.system("python -m spacy download en_core_web_sm")
            self.nlp = spacy.load("en_core_web_sm")
            
        # Load NLI model
        # MoritzLaurer/DeBERTa-v3-base-mnli-v1.1 is excellent for this
        device = 0 if torch.cuda.is_available() else -1
        self.nli_pipeline = pipeline(
            "text-classification", 
            model="MoritzLaurer/DeBERTa-v3-base-mnli-v1.1",
            device=device
        )

    def extract_claims(self, text):
        doc = self.nlp(text)
        return [sent.text.strip() for sent in doc.sents if len(sent.text.strip()) > 5]

    def analyze_claims(self, claims, reference_text):
        results = []
        
        for claim in claims:
            # Combine claim and reference for NLI
            # The model expects "premise" and "hypothesis"
            # Premise = Reference, Hypothesis = Claim
            
            # Using the pipeline with hypothesis template
            # For MNLI, labels are usually 'entailment', 'neutral', 'contradiction'
            # Note: The model MoritzLaurer/DeBERTa-v3-base-mnli-v1.1 returns labels like 'entailment', 'neutral', 'contradiction'
            
            inference = self.nli_pipeline(f"{reference_text} [SEP] {claim}")
            
            label = inference[0]['label']
            score = inference[0]['score']
            
            risk_score = 0
            if label == 'contradiction':
                risk_score = score * 100
            elif label == 'neutral':
                risk_score = score * 50
            else: # entailment
                risk_score = (1 - score) * 20
                
            results.append({
                "claim": claim,
                "label": label,
                "confidence": score,
                "risk_score": round(risk_score, 2)
            })
            
        return results

    def suggest_rewrite(self, analysis_results):
        rewritten_parts = []
        for res in analysis_results:
            if res['label'] == 'entailment':
                rewritten_parts.append(res['claim'])
            elif res['label'] == 'neutral':
                rewritten_parts.append(f"[Note: Partially verified] {res['claim']}")
            else:
                rewritten_parts.append(f"[REMOVED: Potential Hallucination - {res['claim']}]")
        
        return " ".join(rewritten_parts)
