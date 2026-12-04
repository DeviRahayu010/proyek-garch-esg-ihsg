from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
DATA_CSV = ROOT / "data" / "dataset_gabungan.csv"
HASIL_R = ROOT / "hasil"
HASIL_PY = ROOT / "hasil_python"
DB_PATH = ROOT / "data" / "proyek.sqlite"
INDEKS = ["SRI-KEHATI", "ESGQKEHATI", "ESGSKEHATI", "IDXESGL", "IHSG"]
# nama model -> (o, dist): o=0 GARCH, o=1 GJR-GARCH
MODEL_GRID = {
    "GARCH-Gaussian": (0, "normal"),
    "GARCH-Student-t": (0, "t"),
    "GJR-GARCH-Gaussian": (1, "normal"),
    "GJR-GARCH-Student-t": (1, "t"),
}
TEST_FRAC = 0.2
START_RET = 1  # return pertama = hari kedua
HARI_PERDAGANGAN = 252
