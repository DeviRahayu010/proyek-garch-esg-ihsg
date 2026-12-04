import sys
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT))


@pytest.fixture(scope="session")
def returns():
    from garchlib import load_prices, log_returns
    return log_returns(load_prices())


@pytest.fixture(scope="session", autouse=True)
def db():
    from garchlib.db import build
    con = build(ROOT / "data" / "proyek.sqlite"); con.close()
