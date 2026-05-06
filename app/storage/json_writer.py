from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from loguru import logger


class JsonWriter:
    def write(self, df: pd.DataFrame, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        export_df = df.copy()
        if not export_df.empty:
            record_order = pd.Categorical(
                export_df.get("record_type", pd.Series(["company"] * len(export_df))),
                categories=["company", "crypto", "market", "user", "wallet", "portfolio", "transaction"],
                ordered=True,
            )
            export_df = export_df.assign(_record_order=record_order)
            export_df = export_df.sort_values(
                by=["_record_order", "source", "sector", "market_cap", "ticker"],
                ascending=[True, True, True, False, True],
                na_position="last",
            ).drop(columns=["_record_order"], errors="ignore")
            export_df = export_df.reset_index(drop=True)
        payload = [_drop_empty_values(record) for record in export_df.to_dict(orient="records")]
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        logger.info("Wrote {} rows to {}", len(df), path)
        return path


def _drop_empty_values(record: dict) -> dict:
    return {key: value for key, value in record.items() if not _is_empty(value)}


def _is_empty(value) -> bool:
    if value is None:
        return True
    try:
        if pd.isna(value):
            return True
    except Exception:
        pass
    if value == "":
        return True
    return False
