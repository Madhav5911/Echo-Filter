from django.db import models


class Review(models.Model):
    """
    Represents one review row in the Echo Filter SQL data store
    (sampled from the Kaggle fake-reviews dataset, ~1000-1500 rows).
    """

    LABEL_CHOICES = [
        ("CG", "Computer Generated / Fake"),
        ("OR", "Original / Genuine"),
    ]

    review_id = models.IntegerField(unique=True)
    product = models.CharField(max_length=255)
    reviewer = models.CharField(max_length=100)
    rating = models.IntegerField()
    verified_purchase = models.BooleanField(default=False)
    review_text = models.TextField()
    true_label = models.CharField(max_length=2, choices=LABEL_CHOICES)
    predicted_label = models.CharField(max_length=2, choices=LABEL_CHOICES, blank=True, null=True)
    fake_probability = models.FloatField(blank=True, null=True)

    class Meta:
        ordering = ["review_id"]

    def __str__(self):
        return f"Review #{self.review_id} ({self.product}) - {self.true_label}"
