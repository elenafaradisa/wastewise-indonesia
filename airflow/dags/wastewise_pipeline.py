"""DAG WasteWise: Excel SIPSN -> raw -> clean -> gold -> analisis -> uji -> PostgreSQL.

Setiap task hanya memanggil skrip yang sudah ada di repo, memakai python dari venv proyek,
dengan direktori kerja = root repo. Jadwal manual karena SIPSN dirilis per tahun.
"""
from __future__ import annotations

import os
from datetime import datetime, timedelta

from airflow.providers.standard.operators.bash import BashOperator # type: ignore
from airflow.sdk import DAG # type: ignore

REPO = os.environ.get("WASTEWISE_HOME", "/opt/wastewise")
PY = os.environ.get("WASTEWISE_PYTHON", "/opt/wastewise-venv/bin/python")


def step(task_id: str, script: str, doc: str, **kw) -> BashOperator:
    """Satu task = satu skrip. set -e agar skrip yang error menggagalkan task."""
    return BashOperator(
        task_id=task_id,
        bash_command=f"set -euo pipefail; {PY} {script}",
        cwd=REPO,
        doc_md=doc,
        **kw,
    )


with DAG(
    dag_id="wastewise_pipeline",
    description="ETL berlapis SIPSN 2020-2024 dan pemuatan gold ke PostgreSQL",
    schedule=None,
    start_date=datetime(2026, 1, 1),
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 0, "execution_timeout": timedelta(minutes=45)},
    tags=["wastewise", "sipsn", "etl"],
    doc_md=__doc__,
) as dag:
    registry = step("registry", "scripts/build_registry.py",
                    "Cek 25 Excel di data/source/<tahun>/ dan tulis config/file_registry.csv.")
    raw = step("raw", "src/wastewise/etl/load.py", "Raw: 25 Excel -> 5 Parquet, nilai tidak diubah.")
    profil_data = step("profil_data", "src/wastewise/etl/profile.py", "Profiling raw -> docs/.")
    clean = step("clean", "src/wastewise/etl/clean.py", "Clean: nama dibakukan, nilai tidak valid + bendera.")
    gold = step("gold", "src/wastewise/etl/gold.py", "Gold: dimensi, fakta, agregat.")
    verifikasi_excel = step("verifikasi_excel", "scripts/check_gold_vs_excel.py",
                            "Bandingkan fact_capaian dengan Excel asli.")
    quality = step("kualitas_data", "src/wastewise/etl/quality.py",
                   "status_data_wilayah, cakupan_data, anomali_data.")

    ranking = step("analisis_ranking", "src/wastewise/analysis/ranking.py", "Peringkat & ketimpangan.")
    trend = step("analisis_tren", "src/wastewise/analysis/trend.py", "Tren panel.")
    scenario = step("analisis_skenario", "src/wastewise/analysis/scenario.py", "Skenario kompos.")
    cluster = step("analisis_klaster", "src/wastewise/analysis/cluster.py",
                   "Klaster (sekitar 10 menit karena bootstrap).",
                   execution_timeout=timedelta(minutes=90))
    klasifikasi = step("analisis_klasifikasi", "src/wastewise/analysis/klasifikasi.py",
                       "Klasifikasi tingkat pengelolaan (Random Forest, validasi silang per daerah).")
    profil_kabkota = step("profil_kabkota", "src/wastewise/analysis/profil.py", "Profil per kab/kota.")

    uji_gold = step("uji_gold", "-m pytest -q tests",
                    "Gerbang mutu: tes gold harus lulus sebelum dimuat ke Postgres.")
    muat_postgres = step("muat_postgres", "src/wastewise/etl/to_postgres.py",
                         "Muat semua tabel gold ke PostgreSQL schema gold.")

    registry >> raw >> [profil_data, clean]
    clean >> gold >> [verifikasi_excel, quality, ranking, trend, scenario, cluster, klasifikasi]
    [quality, ranking, cluster] >> profil_kabkota
    [profil_data, verifikasi_excel, trend, scenario, klasifikasi, profil_kabkota] >> uji_gold >> muat_postgres