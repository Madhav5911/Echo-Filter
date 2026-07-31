# EchoFilter

EchoFilter is a Flask web app that helps users assess whether marketplace review text looks **fake** or **genuine**. It supports Amazon, Flipkart, and Myntra as source labels, without scraping their websites.

> Predictions are model estimates, not proof of fraud. The baseline model is for education and prototyping; train it on a larger, carefully labelled e-commerce dataset before any real decision-making use.

## Features

- Registration, sign-in, logout, and per-user analysis history
- One-review prediction form with platform, product, URL, and rating metadata
- CSV batch imports with Excel (`.xlsx`) export
- TF-IDF + Logistic Regression baseline with a saved model bundle
- Explainable signals for generic promotion, repeated wording, excessive punctuation/capitalization, and very short text

## Setup

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python train_model.py
python app.py
```

Open `http://127.0.0.1:5000`, create an account, and start a review check. Set a non-default `SECRET_KEY` environment variable before deployment.

## CSV format

`review_text` is required. `platform`, `product_name`, `rating`, and `review_date` are optional. See `data/sample_reviews.csv`.

## Model and data

`train_model.py` trains and evaluates a versioned TF-IDF/Logistic Regression model, writing `models/review_classifier.joblib` and `models/evaluation_report.json`. The included `data/training_reviews.csv` is a compact demonstration corpus so the project works offline. Replace it with a suitably licensed public, labelled review dataset following `docs/dataset.md` before relying on accuracy figures.

## Tests

```powershell
python -m unittest discover -s tests -v
```
