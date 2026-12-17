# Phishing Email Detector

A machine-learning tool that detects phishing emails, built as a university
AI-security course project (personal project, developed with AI assistance).

## What it does
- Builds a self-constructed dataset of 400 campus-style emails
- Extracts features: sensitive keywords, URL/domain analysis, sender
  consistency, urgency language, personal-information requests, exclamation counts
- Compares Naive Bayes vs Logistic Regression (scikit-learn)
- Batch detection + a tkinter GUI for single-email checks

## Results (on the self-constructed dataset)
- Naive Bayes accuracy: 97.50%
- Logistic Regression accuracy: 100.00%

Note: the dataset is synthetic and highly separable, so these numbers do
not represent real-world performance. The point of the project is the full
pipeline: data generation, feature engineering, model comparison, GUI.

## Run
```bash
pip install -r requirements.txt
python src/train_pipeline.py   # train & evaluate
python src/gui.py              # launch GUI
```

## Structure
- `src/` dataset generator, feature extraction, training, evaluation, detector, GUI
- `data/` dataset and keyword/domain lists
- `demo_screenshots/` confusion matrices, feature importance, GUI screenshot
