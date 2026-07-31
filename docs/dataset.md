# Training data guidance

The bundled `training_reviews.csv` is deliberately small and only proves that the training pipeline works. It does **not** establish real-world accuracy for Amazon, Flipkart, or Myntra.

Before production use, obtain a suitably licensed public or organization-approved dataset with at least these columns:

```text
review_text,label
review content here,0
deceptive review here,1
```

Use `0` for genuine and `1` for fake/deceptive. Remove duplicates, empty text, personal information, and data you do not have the right to process. Keep the training source and split methodology documented. Replace `data/training_reviews.csv`, run `python train_model.py`, and review the generated `models/evaluation_report.json` before deployment.
