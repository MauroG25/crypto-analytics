from django.shortcuts import render
from rest_framework import viewsets
from rest_framework.response import Response
from core.models import Asset, Price, Prediction
from .serializers import PriceSerializer , PredictionSerializer


class PriceViewset(viewsets.ReadOnlyModelViewSet):
    
    serializer_class = PriceSerializer

    def get_queryset(self):

        asset_id = self.request.query_params.get('asset_id')
        limit = int(self.request.query_params.get('limit', 500))

        qs = Price.objects.all().order_by('-timestamp')

        if asset_id:
            qs = qs.filter(asset__id=asset_id)
        return qs[:limit]

class PredictionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = PredictionSerializer         # Define el serializer a usar

    def get_queryset(self):
        # Lee filtros opcionales desde la query string (ej. ?asset_id=1&horizon=60&limit=50)
        asset_id = self.request.query_params.get('asset_id')                   # Filtra por activo
        horizon = self.request.query_params.get('horizon')                     # Filtra por horizonte (minutos)
        model_name = self.request.query_params.get('model')                    # Filtra por nombre de modelo
        limit = int(self.request.query_params.get('limit', 100))               # Limita el número de resultados (por defecto 100)

        # Construye el queryset base, ordenado del más cercano en el tiempo hacia atrás
        qs = Prediction.objects.all().order_by('-target_timestamp')            # Ordena por el momento al que aplica la predicción

        # Aplica filtros si fueron provistos
        if asset_id:
            qs = qs.filter(asset_id=asset_id)                                  # Filtra por activo específico
        if horizon:
            qs = qs.filter(horizon_minutes=int(horizon))                       # Filtra por horizonte exacto
        if model_name:
            qs = qs.filter(model_name=model_name)                              # Filtra por nombre de modelo

        return qs[:limit]