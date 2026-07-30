"""
Echo Filter - Dataset Preparation Script
-----------------------------------------
This script builds the working dataset used to train the Echo Filter
fake-review-detection model.

HOW TO USE WITH REAL KAGGLE DATA (recommended):
1. Download a fake-reviews dataset from Kaggle, e.g.:
   - "Fake Reviews Dataset" by mexwell
   - "Deceptive Opinion Spam Corpus" by rtatman
   Save the CSV as data/kaggle_raw.csv with at least these columns:
   text_, label   (label: 'CG' = computer generated/fake, 'OR' = original/genuine)
2. Run:  python generate_dataset.py --source kaggle
   This will sample 1200 rows (stratified across both classes) from
   data/kaggle_raw.csv into data/reviews.csv, which the rest of the
   app reads from.

FALLBACK (no internet / no Kaggle file present):
   Run: python generate_dataset.py
   This synthesizes a structurally similar 1200-row dataset so the
   whole pipeline (training, Flask API, Streamlit UI, Django backend)
   is runnable end-to-end in VS Code without any external download.
   Swap in the real Kaggle CSV any time using the --source kaggle flag.
"""

import argparse
import os
import random
import csv

random.seed(42)

OUT_PATH = os.path.join(os.path.dirname(__file__), "reviews.csv")
RAW_KAGGLE_PATH = os.path.join(os.path.dirname(__file__), "kaggle_raw.csv")

SAMPLE_SIZE = 1200  # within the requested 1000-1500 range

# ---------------------------------------------------------------------
# Building blocks used to synthesize realistic-looking review text.
# Fake reviews tend to be generic, overly enthusiastic, repetitive,
# and short on specific product detail. Genuine reviews tend to
# mention specifics (sizing, delivery, defects, comparisons, usage).
# ---------------------------------------------------------------------

PRODUCTS = [
    "wireless earbuds", "yoga mat", "coffee maker", "running shoes",
    "laptop stand", "bluetooth speaker", "office chair", "backpack",
    "skincare cream", "kitchen knife set", "phone case", "desk lamp",
    "air fryer", "water bottle", "gaming mouse", "bed sheets",
    "sunglasses", "electric toothbrush", "camera tripod", "wall clock",
]

FAKE_TEMPLATES = [
    "Amazing {p}!!! Best purchase ever, highly recommend to everyone!!!",
    "This {p} changed my life, five stars, will buy again and again!",
    "Excellent quality {p}, super fast shipping, perfect in every way!",
    "I love love love this {p}, everyone should buy it right now!",
    "Great {p} great price great seller great everything, 10/10!",
    "Wow just wow, this {p} is the best product I have ever bought online.",
    "Perfect {p}, exceeded all my expectations, no complaints at all!",
    "Best {p} on the market, buy it now you will not regret it!!!",
    "Absolutely fantastic {p}, five stars, amazing amazing amazing.",
    "This {p} is a game changer, incredible value, must buy item!",
]

GENUINE_TEMPLATES = [
    "The {p} arrived two days late but works fine, sound is decent for the price.",
    "Good {p} overall, though the stitching on one side started to fray after 3 weeks.",
    "I compared this {p} with the one from another brand and this runs a bit smaller.",
    "Works as described. The {p} battery lasts about 6 hours with moderate use.",
    "Decent {p} for the price, but customer service took a while to respond to my query.",
    "The {p} is sturdy but heavier than expected, around 1.2kg based on my kitchen scale.",
    "Not bad, the {p} developed a small crack after being dropped once, otherwise fine.",
    "Mixed feelings about this {p} - packaging was damaged but the item itself was okay.",
    "The {p} color was slightly different from the photos, more muted in person.",
    "Solid {p}, I've used it daily for two months, one button feels a bit loose now.",
]

REVIEWER_NAMES = [
    "A. Kumar", "priya_s", "mike92", "j.wilson", "reviewer123", "sara_t",
    "davidlee", "aisha_k", "tom_b", "linda_r", "nikhil.v", "kate_w",
]


def synthesize_row(idx):
    product = random.choice(PRODUCTS)
    is_fake = random.random() < 0.5
    if is_fake:
        text = random.choice(FAKE_TEMPLATES).format(p=product)
        rating = random.choice([5, 5, 5, 4])
        verified = random.choice([0, 0, 1])
    else:
        text = random.choice(GENUINE_TEMPLATES).format(p=product)
        rating = random.choice([2, 3, 3, 4, 4, 5])
        verified = random.choice([1, 1, 1, 0])

    return {
        "review_id": idx,
        "product": product,
        "reviewer": random.choice(REVIEWER_NAMES),
        "rating": rating,
        "verified_purchase": verified,
        "text_": text,
        "label": "CG" if is_fake else "OR",  # CG = fake/computer-generated, OR = genuine
    }


def build_synthetic_dataset(n=SAMPLE_SIZE):
    rows = [synthesize_row(i) for i in range(1, n + 1)]
    return rows


def build_from_kaggle(n=SAMPLE_SIZE):
    import pandas as pd
    df = pd.read_csv(RAW_KAGGLE_PATH)
    df = df.dropna(subset=["text_", "label"])
    # Stratified sample across both classes to stay systematic (~n rows)
    per_class = n // df["label"].nunique()
    sampled = (
        df.groupby("label", group_keys=False)
        .apply(lambda g: g.sample(min(len(g), per_class), random_state=42))
    )
    sampled = sampled.sample(frac=1, random_state=42).reset_index(drop=True)
    return sampled.to_dict("records")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", choices=["synthetic", "kaggle"], default="synthetic")
    parser.add_argument("--n", type=int, default=SAMPLE_SIZE)
    args = parser.parse_args()

    if args.source == "kaggle":
        if not os.path.exists(RAW_KAGGLE_PATH):
            raise FileNotFoundError(
                f"{RAW_KAGGLE_PATH} not found. Download a Kaggle fake-reviews "
                "CSV and save it there first (see docstring at top of this file)."
            )
        rows = build_from_kaggle(args.n)
        fieldnames = list(rows[0].keys())
    else:
        rows = build_synthetic_dataset(args.n)
        fieldnames = list(rows[0].keys())

    with open(OUT_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {len(rows)} rows to {OUT_PATH} (source={args.source})")


if __name__ == "__main__":
    main()
