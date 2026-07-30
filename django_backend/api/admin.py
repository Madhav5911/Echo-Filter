from django.contrib import admin
from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("review_id", "product", "reviewer", "rating", "true_label", "predicted_label", "fake_probability")
    list_filter = ("true_label", "predicted_label", "verified_purchase")
    search_fields = ("product", "reviewer", "review_text")
