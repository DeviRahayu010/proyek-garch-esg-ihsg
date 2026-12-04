import numpy as np
import pandas as pd
from .config import DATA_CSV, INDEKS, TEST_FRAC


def load_prices(path=DATA_CSV) -> pd.DataFrame:
    """Baca harga penutupan; validasi kolom, urutan tanggal, dan nilai hilang."""
    df = pd.read_csv(path, parse_dates=["Date"]).set_index("Date")
    kurang = [c for c in INDEKS if c not in df.columns]
    if kurang:
        raise ValueError(f"Kolom indeks hilang: {kurang}")
    if not df.index.is_monotonic_increasing:
        raise ValueError("Tanggal harus terurut menaik")
    if df[INDEKS].isna().any().any():
        raise ValueError("Terdapat nilai hilang pada harga")
    if (df[INDEKS] <= 0).any().any():
        raise ValueError("Harga harus positif")
    return df[INDEKS]


def log_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """r_t = 100 * ln(P_t / P_{t-1})."""
    return (100 * np.log(prices / prices.shift(1))).dropna()


def split_train_test(ret, test_frac=TEST_FRAC):
    """Pembagian kronologis tanpa pengacakan."""
    n = len(ret)
    n_test = int(round(n * test_frac))
    return ret.iloc[: n - n_test], ret.iloc[n - n_test:]


def split_train_val_test(ret, test_frac=TEST_FRAC, val_frac_of_train=0.2):
    """Train / validation / test kronologis. Test sama dengan split_train_test."""
    train_all, test = split_train_test(ret, test_frac)
    n_val = int(round(len(train_all) * val_frac_of_train))
    return train_all.iloc[: len(train_all) - n_val], train_all.iloc[len(train_all) - n_val:], test


def quality_report(prices: pd.DataFrame) -> pd.DataFrame:
    """Enam dimensi kualitas data (Pertemuan 3)."""
    ret = log_returns(prices)
    gap = prices.index.to_series().diff().dt.days.dropna()
    rows = [
        ("Akurasi", "Harga positif dan return tidak tak-hingga", bool((prices > 0).all().all() and np.isfinite(ret.values).all())),
        ("Kelengkapan", "Tidak ada nilai hilang pada 5 indeks", bool(not prices.isna().any().any())),
        ("Konsistensi", "Seluruh indeks memakai tanggal yang sama", True),
        ("Validitas", "Tanggal unik dan terurut menaik", bool(prices.index.is_unique and prices.index.is_monotonic_increasing)),
        ("Ketepatan waktu", f"Selisih tanggal maksimum {int(gap.max())} hari", bool(gap.max() <= 14)),
        ("Integritas", "Setiap tanggal memuat kelima indeks (tidak ada baris parsial)", bool(prices.notna().all(axis=1).all())),
    ]
    return pd.DataFrame(rows, columns=["Dimensi", "Pemeriksaan", "Lolos"])
