import requests
import pandas as pd
from core.models import Asset, Price, Prediction

# URL base de CoinGecko
BASE_URL = "https://api.coingecko.com/api/v3"

# ⚠️ Aquí colocamos la API Key directamente (no recomendado en producción)
API_KEY = ""  # reemplaza con tu clave real

def fetch_market_chart(coingecko_id: str, vs_currency: str = "usd", days: int = 7):
    url = f"https://api.coingecko.com/api/v3/coins/{coingecko_id}/market_chart"
    # ⚠️ Cambiamos interval a 'daily' (aceptado en plan gratuito)
    params = {"vs_currency": vs_currency, "days": days, "interval": "daily"}
    headers = {"x-cg-pro-api-key": API_KEY}
    r = requests.get(url, params=params, headers=headers, timeout=30)
    r.raise_for_status()
    data = r.json()
    prices = data.get("prices", [])
    df = pd.DataFrame(prices, columns=["timestamp_ms", "price"])
    df["timestamp"] = pd.to_datetime(df["timestamp_ms"], unit="ms", utc=True)
    return df[["timestamp", "price"]]

def upsert_prices(asset: Asset, df: pd.DataFrame):
    """
    Inserta o actualiza precios en la base de datos.a
    """
    created = 0
    for _, row in df.iterrows():
        ts = row["timestamp"].to_pydatetime()
        price = row["price"]
        obj, was_created = Price.objects.update_or_create(
            asset=asset,
            timestamp=ts,
            defaults={"price": price, "close": price}
        )
        if was_created:
            created += 1
    return created

def ingest_asset_prices(symbol: str, coingecko_id: str, days: int = 7):
    """
    Crea el Asset si no existe y descarga/ingesta precios.
    """
    asset, _ = Asset.objects.get_or_create(
        symbol=symbol.upper(),
        coingecko_id=coingecko_id,
        defaults={"name": symbol.upper()}
    )
    df = fetch_market_chart(coingecko_id, "usd", days)
    created = upsert_prices(asset, df)
    return asset, created
def generate_sma_prediction(asset_symbol: str, window: int = 7, horizon_minutes: int = 60):
    """
    Genera una predicción simple usando media móvil (SMA).
    - asset_symbol: símbolo del activo (ej. 'BTC')
    - window: tamaño de la ventana para SMA
    - horizon_minutes: horizonte de predicción en minutos
    """
    # Obtiene el asset
    asset = Asset.objects.get(symbol=asset_symbol.upper())
    
    # Obtiene los últimos precios
    prices = Price.objects.filter(asset=asset).order_by('-timestamp')[:window]
    if not prices:
        return None
    
    # Convierte a DataFrame
    df = pd.DataFrame(list(prices.values('timestamp', 'price')))
    
    # Calcula la media móvil
    sma_value = df['price'].mean()
    
    # Define el target_timestamp (ejemplo: último timestamp + horizonte)
    last_ts = df['timestamp'].max()
    target_ts = last_ts + pd.Timedelta(minutes=horizon_minutes)
    
    # Crea la predicción en la BD
    prediction = Prediction.objects.create(
        asset=asset,
        horizon_minutes=horizon_minutes,
        target_timestamp=target_ts,
        predicted_price=sma_value,
        model_name="SMA",
        parameters={"window": window}
    )
    
    return prediction