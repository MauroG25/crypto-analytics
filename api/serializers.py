from rest_framework import serializers
from core.models import Price

class PriceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Price
        fields = ['timestamp', 'price', 'open', 'high', 'low', 'close', 'volume']