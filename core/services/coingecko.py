import requests
import pandas as pd
from core.models import Asset, Price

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
