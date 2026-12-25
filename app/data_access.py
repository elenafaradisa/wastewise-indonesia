"""Akses data gold untuk dashboard.

Sumber utama: PostgreSQL schema `gold` (diisi Airflow, task muat_postgres).
Cadangan: data/gold/*.parquet jika Postgres tidak aktif.
Pemakaian di halaman: gold("nama_tabel").
"""
from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import streamlit as st
from sqlalchemy import create_engine, text

GOLD = Path(__file__).resolve().parents[1] / "data" / "gold"
SCHEMA = "gold"
DB_URL = os.environ.get(
    "WASTEWISE_DB_URL", "postgresql+psycopg2://wastewise:wastewise@localhost:5433/wastewise")


@st.cache_resource
def _engine():
    """Koneksi Postgres, atau None jika tidak tersedia."""
    try:
        eng = create_engine(DB_URL, connect_args={"connect_timeout": 3})
        with eng.connect() as c:
            c.execute(text("SELECT 1"))
        return eng
    except Exception:
        return None


def sumber_data() -> str:
    """Untuk ditampilkan di footer/sidebar: dari mana data dibaca."""
    return "PostgreSQL" if _engine() is not None else "file Parquet (data/gold)"


@st.cache_data(ttl=600)
def gold(name: str) -> pd.DataFrame:
    """Baca satu tabel gold."""
    eng = _engine()
    if eng is not None:
        return pd.read_sql_table(name, eng, schema=SCHEMA)
    return pd.read_parquet(GOLD / f"{name}.parquet")