"""Tahap Load ke gudang data: semua tabel data/gold/*.parquet -> PostgreSQL schema `gold`.

Semua tabel dimuat dalam satu transaksi; kalau satu gagal, semuanya dibatalkan.
Jumlah baris di Postgres dicocokkan dengan Parquet (beda = error).

Jalankan dari root repo: python src/wastewise/etl/to_postgres.py
"""
from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[3]
GOLD = ROOT / "data" / "gold"
SCHEMA = os.environ.get("WASTEWISE_DB_SCHEMA", "gold")
DB_URL = os.environ.get(
    "WASTEWISE_DB_URL", "postgresql+psycopg2://wastewise:wastewise@postgres:5432/wastewise")


def run() -> pd.DataFrame:
    files = sorted(GOLD.glob("*.parquet"))
    assert files, f"Tidak ada Parquet di {GOLD}; jalankan tahap gold dulu"
    waktu_muat = pd.Timestamp.now("UTC").floor("s")
    engine = create_engine(DB_URL)
    catatan = []

    with engine.begin() as conn:
        conn.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{SCHEMA}"'))
        for f in files:
            df = pd.read_parquet(f)
            df.to_sql(f.stem, conn, schema=SCHEMA, if_exists="replace", index=False,
                      chunksize=1000, method="multi")
            n_db = conn.execute(text(f'SELECT COUNT(*) FROM "{SCHEMA}"."{f.stem}"')).scalar_one()
            assert n_db == len(df), f"{f.stem}: Parquet {len(df)} baris, Postgres {n_db} baris"
            catatan.append({"tabel": f.stem, "n_baris": len(df), "n_kolom": df.shape[1],
                            "waktu_muat": waktu_muat})
        log = pd.DataFrame(catatan)
        log.to_sql("_log_muat", conn, schema=SCHEMA, if_exists="replace", index=False)

    print(f"{len(log)} tabel dimuat ke schema '{SCHEMA}' ({log['n_baris'].sum()} baris):")
    print(log[["tabel", "n_baris", "n_kolom"]].to_string(index=False))
    return log


if __name__ == "__main__":
    run()