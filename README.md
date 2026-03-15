---
title: Hallucination Risk Early Warning
emoji: 🔴
colorFrom: red
colorTo: indigo
sdk: streamlit
sdk_version: 1.31.0
app_file: app.py
pinned: false
---

# Hallucination Risk Early Warning Dashboard

This project is part of the **50 Day AI Challenge (Day 10)**.

## 🧠 Problem
AI hallucinations are often discovered too late, leading to trust issues and misinformation. This tool provides a **proactive signaling system** to detect unsupported claims in AI outputs.

## 🚀 Features
- **Atomic Claim Extraction**: Uses spaCy to break down long AI responses into verifiable sentences.
- **NLI Deep Verification**: Leverages `DeBERTa-v3` to check if a provided reference entails or contradicts each claim.
- **Dynamic Risk Scoring**: Provides a visual gauge and claim-level risk indicator.
- **Safe Rewrite**: Automatically generates a filtered version of the response, removing or flagging high-risk hallucinations.

## 🛠️ Tech Stack
- **Frontend**: Streamlit + Custom CSS (Vibrant Dark Mode)
- **Engine**: Transformers (NLI Pipeline) + spaCy
- **Visuals**: Plotly

## 🏗️ Local Setup
1. Clone the repo
2. `pip install -r requirements.txt`
3. `streamlit run app.py`

---
*Built for safety and explainability in the age of LLMs.*
