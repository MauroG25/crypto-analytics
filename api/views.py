from django.shortcuts import render
from rest_framework import viewsets
from rest_framework.response import Response
from core.models import Asset, Price, Prediction
from .serializers import PriceSerializer


class PriceViewset(viewsets.ReadOnlyModelViewSet):
    
    serializer_class = PriceSerializer

    def get_queryset(self):

        asset_id = self.request.query_params.get('asset_id')
        limit = int(self.request.query_params.get('limit', 500))

        qs = Price.objects.all().order_by('-timestamp')

        if asset_id:
            qs = qs.filter(asset__id=asset_id)
        return qs[:limit]
    