import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from garchlib.db import build, query
con = build()
for t in ["indeks", "harga", "return_harian", "evaluasi_model", "parameter_model", "model_terpilih", "oos", "drift_parameter"]:
    print(t, con.execute(f"select count(*) from {t}").fetchone()[0])
