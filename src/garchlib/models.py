import numpy as np
from arch import arch_model
from scipy import stats
from .config import MODEL_GRID, HARI_PERDAGANGAN


def fit_model(x, model="GJR-GARCH-Student-t", orde=(1, 1)):
    """Estimasi satu model; mean konstan. Mengembalikan hasil arch (atau None bila gagal)."""
    if model not in MODEL_GRID:
        raise ValueError(f"Model tidak dikenal: {model}")
    o, dist = MODEL_GRID[model]
    p, q = orde
    am = arch_model(np.asarray(x, float), mean="Constant", vol="GARCH", p=p, o=o, q=q, dist=dist, rescale=False)
    try:
        return am.fit(disp="off", options={"maxiter": 1000})
    except Exception:
        return None


def _param(res, name, default=0.0):
    return float(res.params.get(name, default))


def persistence(res):
    """alpha + beta + gamma/2 untuk orde (1,1)."""
    pr = res.params
    a = sum(v for k, v in pr.items() if k.startswith("alpha["))
    b = sum(v for k, v in pr.items() if k.startswith("beta["))
    g = sum(v for k, v in pr.items() if k.startswith("gamma["))
    return float(a + b + g / 2)


def half_life(pers):
    return float(np.log(0.5) / np.log(pers)) if 0 < pers < 1 else float("inf")


def forecast_variance(res, horizon=1):
    """Ramalan varians harian (persen^2) untuk 1..horizon hari ke depan."""
    f = res.forecast(horizon=horizon, reindex=False)
    return np.asarray(f.variance.values[-1], float)


def annual_vol(res, n_hari=HARI_PERDAGANGAN):
    return float(np.sqrt(np.mean(res.conditional_volatility ** 2) * n_hari))


def one_step_variance_fixed(res, x_all, n_fit):
    """Varians satu-langkah untuk data setelah n_fit dengan parameter tetap dari fit pada n_fit pertama."""
    am = arch_model(np.asarray(x_all, float), mean="Constant", vol="GARCH",
                    p=res.model.volatility.p, o=res.model.volatility.o, q=res.model.volatility.q,
                    dist="t" if "nu" in res.params.index else "normal", rescale=False)
    full = am.fix(res.params)
    return np.asarray(full.conditional_volatility ** 2)[n_fit:]


def qlike(proxy, h):
    proxy, h = np.asarray(proxy, float), np.asarray(h, float)
    return float(np.mean(np.log(h) + proxy / h))


def mse(proxy, h):
    proxy, h = np.asarray(proxy, float), np.asarray(h, float)
    return float(np.mean((proxy - h) ** 2))


def lower_quantile(res, h, level=0.05):
    """Kuantil bawah return satu-langkah: mu + sqrt(h)*q (Student-t baku bila ada nu)."""
    mu = float(res.params["mu"])
    if "nu" in res.params.index:
        nu = float(res.params["nu"])
        q = stats.t.ppf(level, nu) * np.sqrt((nu - 2) / nu)
    else:
        q = stats.norm.ppf(level)
    return mu + np.sqrt(h) * q


def kupiec_pof(n_exc, n, level):
    """Uji Kupiec proportion-of-failures (LR ~ chi2(1))."""
    x, p = n_exc, level
    if x in (0, n):
        ll_h1 = 0.0
    else:
        ll_h1 = x * np.log(x / n) + (n - x) * np.log(1 - x / n)
    ll_h0 = x * np.log(p) + (n - x) * np.log(1 - p)
    lr = -2 * (ll_h0 - ll_h1)
    return float(lr), float(1 - stats.chi2.cdf(lr, 1))
