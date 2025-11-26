from rest_framework import serializers
from core.models import Price, Prediction

class PriceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Price
        fields = ['timestamp', 'price', 'open', 'high', 'low', 'close', 'volume']

class PredictionSerializer(serializers.ModelSerializer):
    # Opcional: expone un alias "timestamp" mapeado a target_timestamp para compatibilidad con el frontend
    timestamp = serializers.DateTimeField(source='target_timestamp', read_only=True)  # Crea un campo 'timestamp' que lee de 'target_timestamp'

    class Meta:
        model = Prediction  # Indica que este serializer se basa en el modelo Prediction
        # Define qué campos del modelo (y calculados) se enviarán en la respuesta JSON
        fields = [
            'asset',             # FK al Asset (puede serializarse como ID)
            'created_at',        # Cuándo se generó la predicción
            'target_timestamp',  # Para cuándo aplica la predicción
            'timestamp',         # Alias para compatibilidad (lee de target_timestamp)
            'horizon_minutes',   # Horizonte de predicción
            'predicted_price',   # Precio predicho
            'model_name',        # Nombre del modelo (SMA, LR, ARIMA, etc.)
            'parameters',        # Metadata/hiperparámetros del modelo en JSON
        ]
        # Si prefieres devolver solo IDs en asset, esto ya es el comportamiento por defecto
        # Si quisieras un nested serializer del Asset, se puede definir aparte.