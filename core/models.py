from django.db import models

class Asset(models.Model):
    symbol = models.CharField(max_length=20, unique=True)  # Ej: 'BTC', 'ETH'
    coingecko_id = models.CharField(max_length=100, unique=True)  # Ej: 'bitcoin', 'ethereum'
    name = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.symbol} - {self.name}"
class Price(models.Model):
    asset = models.ForeignKey(Asset, on_delete=models.CASCADE, related_name='prices')
    timestamp = models.DateTimeField(db_index=True)
    price = models.DecimalField(max_digits=20, decimal_places=8)

    # Campos opcionales para OHLC
    open = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    high = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    low = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    close = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    volume = models.DecimalField(max_digits=24, decimal_places=8, null=True, blank=True)

    class Meta:
        unique_together = ('asset', 'timestamp')
        ordering = ['timestamp']

class Prediction(models.Model):
    asset = models.ForeignKey(Asset, on_delete=models.CASCADE, related_name='predictions')
    created_at = models.DateTimeField(auto_now_add=True)
    horizon_minutes = models.IntegerField(default=60)  # horizonte de predicción
    target_timestamp = models.DateTimeField()  # para cuándo es la predicción
    predicted_price = models.DecimalField(max_digits=20, decimal_places=8)
    model_name = models.CharField(max_length=50)  # Ej: 'SMA', 'LR', 'ARIMA'
    parameters = models.JSONField(default=dict)  # guarda metadata del modelo

    class Meta:
        
        ordering = ['-created_at']