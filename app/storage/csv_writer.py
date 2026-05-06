from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from loguru import logger


class CsvWriter:
    def write(self, df: pd.DataFrame, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        export_df = df.drop(columns=["quote_type"], errors="ignore").copy()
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
        export_df.to_csv(path, index=False, encoding="utf-8")
        logger.info("Wrote {} rows to {}", len(df), path)
        return path

    def write_json(self, df: pd.DataFrame, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        export_df = df.drop(columns=["quote_type"], errors="ignore").copy()
        if not export_df.empty:
            asset_order = pd.Categorical(
                export_df["asset_type"],
                categories=["Stock", "Crypto", "Other"],
                ordered=True,
            )
            export_df = export_df.assign(_asset_order=asset_order)
            export_df = export_df.sort_values(
                by=["_asset_order", "source", "sector", "market_cap", "ticker"],
                ascending=[True, True, True, False, True],
                na_position="last",
            ).drop(columns=["_asset_order"])
            export_df = export_df.reset_index(drop=True)
        payload = export_df.to_dict(orient="records")
        payload = [_drop_empty_values(record) for record in payload]
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        logger.info("Wrote {} rows to {}", len(df), path)
        return path

    def write_split_exports(self, df: pd.DataFrame, export_dir: Path) -> dict[str, Path]:
        export_dir.mkdir(parents=True, exist_ok=True)
        paths: dict[str, Path] = {}

        split_dir = export_dir / "split"
        split_dir.mkdir(parents=True, exist_ok=True)

        if "record_type" in df.columns:
            for record_type in sorted(df["record_type"].dropna().unique()):
                frame = df[df["record_type"] == record_type]
                csv_path = split_dir / f"{record_type}.csv"
                json_path = split_dir / f"{record_type}.json"
                self.write(frame, csv_path)
                self.write_json(frame, json_path)
                paths[str(record_type)] = csv_path

        source_dir = export_dir / "by_source"
        source_dir.mkdir(parents=True, exist_ok=True)
        market_types = ["company", "crypto", "market"]
        market_sources = df[df["record_type"].isin(market_types)]["source"].dropna().unique() if "record_type" in df.columns else df["source"].dropna().unique()
        for source in sorted(market_sources):
            source_frame = df[df["source"] == source]
            csv_path = source_dir / f"{source}.csv"
            json_path = source_dir / f"{source}.json"
            self.write(source_frame, csv_path)
            self.write_json(source_frame, json_path)
            paths[source] = csv_path

        return paths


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
