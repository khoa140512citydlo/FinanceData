from app.transformers.enrich import enrich_financial_data
from app.transformers.normalize import normalize_records


def test_enrich_crypto_asset_type():
    df = normalize_records([{"ticker": "BTC-USD", "name": "Bitcoin USD"}])
    enriched = enrich_financial_data(df)
    assert enriched.loc[0, "asset_type"] == "Crypto"
    assert enriched.loc[0, "sector"] == "Cryptocurrency"
