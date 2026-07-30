from rest_framework import viewsets
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Review
from .serializers import ReviewSerializer


class ReviewViewSet(viewsets.ModelViewSet):
    """
    CRUD API for reviews stored in the SQL data store.
    GET /api/reviews/            -> list (paginated)
    GET /api/reviews/<id>/       -> detail
    GET /api/reviews/?true_label=CG  -> filter fake reviews
    """
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        label = self.request.query_params.get("true_label")
        if label:
            qs = qs.filter(true_label=label)
        return qs


@api_view(["GET"])
def dataset_summary(request):
    total = Review.objects.count()
    fake = Review.objects.filter(true_label="CG").count()
    genuine = total - fake
    return Response({
        "total_reviews": total,
        "fake_reviews": fake,
        "genuine_reviews": genuine,
    })
