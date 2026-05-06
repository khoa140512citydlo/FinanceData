from app.transformers.normalize import normalize_records, parse_number


def test_parse_number_suffixes():
    assert parse_number("1.5B") == 1_500_000_000
    assert parse_number("2,500") == 2500
    assert parse_number("-") is None


def test_normalize_records_columns():
    df = normalize_records([{"ticker": "JPM", "marketCap": "1B", "regularMarketPrice": 1}])
    assert list(df.drop(columns=["quote_type"]).columns) == [
        "ticker",
        "name",
        "sector",
        "market_cap",
        "price",
        "volume",
        "currency",
        "source",
        "timestamp",
        "asset_type",
    ]
    assert df.loc[0, "market_cap"] == 1_000_000_000
