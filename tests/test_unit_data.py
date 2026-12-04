import numpy as np, pandas as pd, pytest
from garchlib import load_prices, log_returns, split_train_test, split_train_val_test, INDEKS
from garchlib.data import quality_report


def test_jumlah_data(returns):
    assert len(load_prices()) == 1059 and len(returns) == 1058


def test_return_log_manual():
    p = pd.DataFrame({"a": [100.0, 110.0, 99.0]})
    r = log_returns(p)
    assert np.isclose(r["a"].iloc[0], 100 * np.log(1.1)) and len(r) == 2


def test_split_kronologis_dan_ukuran(returns):
    tr, te = split_train_test(returns)
    assert (len(tr), len(te)) == (846, 212)
    assert tr.index.max() < te.index.min()
    assert str(tr.index[-1].date()) == "2025-07-09" and str(te.index[0].date()) == "2025-07-10"


def test_split_tiga_bagian(returns):
    tr, va, te = split_train_val_test(returns)
    assert len(tr) + len(va) == 846 and len(te) == 212
    assert tr.index.max() < va.index.min() < te.index.min()


def test_validasi_harga_tidak_valid(tmp_path):
    f = tmp_path / "x.csv"
    pd.DataFrame({"Date": ["2021-01-01", "2021-01-02"], **{k: [1.0, -1.0] for k in INDEKS}}).to_csv(f, index=False)
    with pytest.raises(ValueError):
        load_prices(f)


def test_kualitas_data_enam_dimensi():
    q = quality_report(load_prices())
    assert len(q) == 6 and q["Lolos"].all()
