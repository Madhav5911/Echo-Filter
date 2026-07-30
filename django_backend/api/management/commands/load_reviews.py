"""
Loads data/reviews.csv (and predictions from echofilter.db, if present)
into the Django-managed SQL database.

Run after `python manage.py migrate`:
    python manage.py load_reviews
"""
import os
import csv
import sqlite3
from django.core.management.base import BaseCommand
from api.models import Review

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
CSV_PATH = os.path.join(BASE_DIR, "data", "reviews.csv")
PRED_DB_PATH = os.path.join(BASE_DIR, "echofilter.db")


class Command(BaseCommand):
    help = "Load the sampled review dataset into the SQL data store"

    def handle(self, *args, **options):
        predictions = {}
        if os.path.exists(PRED_DB_PATH):
            conn = sqlite3.connect(PRED_DB_PATH)
            cur = conn.cursor()
            cur.execute("SELECT review_id, predicted_label, fake_probability FROM reviews")
            for rid, plabel, prob in cur.fetchall():
                predictions[rid] = (plabel, prob)
            conn.close()

        if not os.path.exists(CSV_PATH):
            self.stderr.write(f"Not found: {CSV_PATH}. Run data/generate_dataset.py first.")
            return

        count = 0
        with open(CSV_PATH, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                rid = int(row["review_id"])
                plabel, prob = predictions.get(rid, (None, None))
                Review.objects.update_or_create(
                    review_id=rid,
                    defaults=dict(
                        product=row["product"],
                        reviewer=row["reviewer"],
                        rating=int(row["rating"]),
                        verified_purchase=bool(int(row["verified_purchase"])),
                        review_text=row["text_"],
                        true_label=row["label"],
                        predicted_label=plabel,
                        fake_probability=prob,
                    ),
                )
                count += 1

        self.stdout.write(self.style.SUCCESS(f"Loaded {count} reviews into the SQL data store."))
