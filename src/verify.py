#!/usr/bin/env python3
"""Independent verification.

Reads the raw NetCDF files with its own code path (different weighting formula,
different aggregation, numpy polyfit for trends) and recomputes a set of
figures. Those are compared with the numbers the rendered page printed in a
real browser (browser_results.json).
"""
import json, re
import h5py
import numpy as np

D = "."
V = ["rsdt", "rsut", "rlut", "rsutcs", "rlutcs"]

def read(v):
    with h5py.File(D + v + ".nc") as f:
        return f[v][:].astype("float64"), f["lat"][:], f["lon"][:]

lat = None
data = {}
for v in V:
    a, la, lo = read(v)
    data[v] = a
    lat = la if lat is None else lat
lon = lo
NM = data["rsdt"].shape[0]

# latitude weights from cell edges, independent of the builder's cos(lat) weights
edges = np.deg2rad(np.arange(-90, 91, 1))
wlat = np.sin(edges[1:]) - np.sin(edges[:-1])          # 180 values
W2 = np.repeat(wlat[:, None], 360, axis=1)

def wmean(field):
    return float((field * W2).sum() / W2.sum())

def box(v, la0, la1, lo0, lo1):
    li = (lat >= la0) & (lat <= la1)
    if lo0 <= lo1:
        oi = (lon >= lo0) & (lon <= lo1)
    else:
        oi = (lon >= lo0) | (lon <= lo1)
    sub = data[v][:, li][:, :, oi]
    w = W2[li][:, oi]
    return float(np.nansum(sub * w) / (np.ones(sub.shape) * w).sum() * 1.0) if False else \
           float(np.tensordot(np.nansum(sub, axis=(1, 2)), np.ones(1))[0] / 1) if False else \
           float((sub * w).sum() / (np.broadcast_to(w, sub.shape)).sum())

def box_series(v, la0, la1, lo0, lo1):
    li = (lat >= la0) & (lat <= la1)
    if lo0 <= lo1:
        oi = (lon >= lo0) & (lon <= lo1)
    else:
        oi = (lon >= lo0) | (lon <= lo1)
    sub = data[v][:, li][:, :, oi]
    w = np.broadcast_to(W2[li][:, oi], sub.shape)
    return (sub * w).sum(axis=(1, 2)) / w.sum(axis=(1, 2))

# month -> year labels from the file's own time axis
with h5py.File(D + "rsdt.nc") as f:
    tdays = f["time"][:]
months = [(2000 + (2 + i) // 12, (2 + i) % 12 + 1) for i in range(NM)]
years = np.array([m[0] for m in months])
full = [y for y in sorted(set(years.tolist())) if (years == y).sum() == 12]

def annual(series):
    return {y: float(np.mean(series[years == y])) for y in full}

def slope_per_decade(series):
    a = annual(series)
    ys = np.array([a[y] for y in full]); xs = np.array(full, dtype="float64")
    k = np.polyfit(xs, ys, 1)[0]
    pred = np.polyval(np.polyfit(xs, ys, 1), xs)
    ss_res = ((ys - pred) ** 2).sum(); ss_tot = ((ys - ys.mean()) ** 2).sum()
    return float(k * 10), float(1 - ss_res / ss_tot)

EG = (22.0, 31.7, 24.7, 36.9)
def eg(v): return box(v, *EG)

g_rsdt = wmean(data["rsdt"].mean(axis=0)); g_rsut = wmean(data["rsut"].mean(axis=0))
g_rlut = wmean(data["rlut"].mean(axis=0))
g_net = wmean((data["rsdt"] - data["rsut"] - data["rlut"]).mean(axis=0))
g_alb_series = box_series("rsut", -89.5, 89.5, 0, 359.5) / box_series("rsdt", -89.5, 89.5, 0, 359.5)
g_alb = float(np.mean(g_alb_series[box_series("rsdt", -89.5, 89.5, 0, 359.5) >= 20]))
g_abs = g_rsdt - g_rsut
g_cresw = float(np.mean(box_series("rsutcs", -89.5, 89.5, 0, 359.5) - box_series("rsut", -89.5, 89.5, 0, 359.5)))
g_crelw = float(np.mean(box_series("rlutcs", -89.5, 89.5, 0, 359.5) - box_series("rlut", -89.5, 89.5, 0, 359.5)))
g_net_series = box_series("rsdt", -89.5, 89.5, 0, 359.5) - box_series("rsut", -89.5, 89.5, 0, 359.5) - box_series("rlut", -89.5, 89.5, 0, 359.5)
g_net_trend, g_net_r2 = slope_per_decade(g_net_series)
g_rsut_trend, _ = slope_per_decade(box_series("rsut", -89.5, 89.5, 0, 359.5))
g_rlut_trend, _ = slope_per_decade(box_series("rlut", -89.5, 89.5, 0, 359.5))

eg_net_s = box_series("rsdt", *EG) - box_series("rsut", *EG) - box_series("rlut", *EG)
eg_net = float(np.mean(eg_net_s))
eg_net_trend, _ = slope_per_decade(eg_net_s)
eg_alb = float(np.mean((box_series("rsut", *EG) / box_series("rsdt", *EG))[box_series("rsdt", *EG) >= 20]))
eg_rlut = eg("rlut"); eg_rsdt = eg("rsdt"); eg_rsut = eg("rsut")
eg_cre = float(np.mean(box_series("rsutcs", *EG) - box_series("rsut", *EG) + box_series("rlutcs", *EG) - box_series("rlut", *EG)))

def zone_net(la0, la1):
    return float(np.mean(box_series("rsdt", la0, la1, 0, 359.5) - box_series("rsut", la0, la1, 0, 359.5) - box_series("rlut", la0, la1, 0, 359.5)))

# Egypt July 2010 (index of that month)
idx = months.index((2010, 7))
chk_rsdt = float(box_series("rsdt", *EG)[idx]); chk_rsut = float(box_series("rsut", *EG)[idx])
chk_rlut = float(box_series("rlut", *EG)[idx]); chk_net = chk_rsdt - chk_rsut - chk_rlut

# unweighted vs weighted global mean of the climatological net
clim_net = (data["rsdt"] - data["rsut"] - data["rlut"]).mean(axis=0)
unw = float(clim_net.mean()); wgt = wmean(clim_net)

# concentration: top 10% of 2-degree blocks by absolute contribution
clim_abs = (data["rsdt"] - data["rsut"]).mean(axis=0)
blk = clim_abs[:180, :360].reshape(90, 2, 180, 2).mean(axis=(1, 3))
bw = wlat.reshape(90, 2).mean(axis=1)
contrib = (blk * bw[:, None]).ravel()
order = np.argsort(contrib)[::-1]
top10 = order[: int(len(order) * 0.1)]
conc = float(contrib[top10].sum() / contrib.sum() * 100)

# extremes on the climatological fields
alb1 = np.where(data["rsdt"].mean(axis=0) >= 20, data["rsut"].mean(axis=0) / np.where(data["rsdt"].mean(axis=0) >= 20, data["rsdt"].mean(axis=0), 1), np.nan)
i_max = np.unravel_index(np.nanargmax(alb1), alb1.shape)
alb_max = float(alb1[i_max])
net1 = clim_net
net_max = float(np.nanmax(net1))

def region_mean(v, la0, la1, lo0, lo1): return box(v, la0, la1, lo0, lo1)
def albedo_of(la0, la1, lo0, lo1):
    """Albedo as the mean of monthly ratios, skipping months whose incoming light is under 20 W m-2."""
    num = box_series("rsut", la0, la1, lo0, lo1)
    den = box_series("rsdt", la0, la1, lo0, lo1)
    keep = den >= 20.0
    return float(np.mean(num[keep] / den[keep]))
antarctic_alb = albedo_of(-89.5, -70, 0, 359.5)
sahara_alb = albedo_of(20, 28, -10 % 360, 30)
amazon_alb = albedo_of(-14, 4, -74 % 360, -48 % 360)
congo_cre = float(np.mean(box_series("rsutcs", -10, 4, 12, 30) - box_series("rsut", -10, 4, 12, 30) + box_series("rlutcs", -10, 4, 12, 30) - box_series("rlut", -10, 4, 12, 30)))

sahel_net = box_series("rsdt", 12, 17, -16 % 360, 30) - box_series("rsut", 12, 17, -16 % 360, 30) - box_series("rlut", 12, 17, -16 % 360, 30)
sahel_jas = float(np.mean([sahel_net[i] for i, m in enumerate(months) if m[1] in (7, 8, 9)]))
arctic_net = box_series("rsdt", 70, 89.5, 0, 359.5) - box_series("rsut", 70, 89.5, 0, 359.5) - box_series("rlut", 70, 89.5, 0, 359.5)
arctic_jja = float(np.mean([arctic_net[i] for i, m in enumerate(months) if m[1] in (6, 7, 8)]))
tibet_cre = float(np.mean(box_series("rsutcs", 28, 38, 78, 100) - box_series("rsut", 28, 38, 78, 100) + box_series("rlutcs", 28, 38, 78, 100) - box_series("rlut", 28, 38, 78, 100)))

checks_spec = [
    ("n_months", NM, 0),
    ("globe_rsdt_mean", g_rsdt, 0.05),
    ("globe_rsut_mean", g_rsut, 0.05),
    ("globe_rlut_mean", g_rlut, 0.05),
    ("globe_net_mean", g_net, 0.02),
    ("globe_albedo_mean", g_alb, 0.002),
    ("globe_abs_sw", g_abs, 0.05),
    ("globe_cre_sw", g_cresw, 0.05),
    ("globe_cre_lw", g_crelw, 0.05),
    ("globe_cre_net", g_cresw + g_crelw, 0.05),
    ("globe_net_trend", g_net_trend, 0.01),
    ("globe_net_trend_r2", g_net_r2, 0.005),
    ("globe_rsut_trend", g_rsut_trend, 0.01),
    ("globe_rlut_trend", g_rlut_trend, 0.01),
    ("egypt_net", eg_net, 0.05),
    ("egypt_rlut", eg_rlut, 0.05),
    ("egypt_albedo", eg_alb, 0.002),
    ("egypt_cre_net", eg_cre, 0.05),
    ("egypt_net_trend", eg_net_trend, 0.01),
    ("zone_net_90S-60S", zone_net(-90, -60), 0.05),
    ("zone_net_60S-30S", zone_net(-60, -30), 0.05),
    ("zone_net_30S-0", zone_net(-30, 0), 0.05),
    ("zone_net_0-30N", zone_net(0, 30), 0.05),
    ("zone_net_30N-60N", zone_net(30, 60), 0.05),
    ("zone_net_60N-90N", zone_net(60, 90), 0.05),
    ("chk_rsdt", chk_rsdt, 0.05), ("chk_rsut", chk_rsut, 0.05),
    ("chk_rlut", chk_rlut, 0.05), ("chk_net", chk_net, 0.05),
    ("unw_net", unw, 0.05), ("wgt_net", wgt, 0.05),
    ("conc_top10_share", conc, 0.2),
    ("ext_alb_max", alb_max, 0.003),
    ("ext_net_max", net_max, 0.2),
    ("antarctic_albedo", antarctic_alb, 0.003),
    ("sahara_albedo", sahara_alb, 0.003),
    ("amazon_albedo", amazon_alb, 0.003),
    ("congo_cre_net", congo_cre, 0.05),
    ("sahel_net_jas", sahel_jas, 0.05),
    ("arctic_net_jja", arctic_jja, 0.05),
    ("tibet_cre_net", tibet_cre, 0.05),
]

br = json.load(open("."))
rendered = br["rendered"]

def num(s):
    if s is None:
        return None
    m = re.search(r"[-+]?\d[\d,]*\.?\d*", s.replace("\u2212", "-"))
    return float(m.group(0).replace(",", "")) if m else None

rows, ok_all = [], True
for key, expected, tol in checks_spec:
    got = num(rendered.get(key))
    exp = round(float(expected), 4)
    ok = (got is not None) and (abs(got - exp) <= max(tol, abs(exp) * 1e-6))
    if got is None:
        ok = False
    ok_all = ok_all and ok
    rows.append({"key": key, "expected": exp, "rendered": got, "pass": bool(ok)})

out = {"total": len(rows), "all_pass": ok_all, "checks": rows,
       "self_test": {"steps": br["self_test"]["steps"],
                     "errors": br["self_test"]["errors"] + br["self_test"]["problems"]},
       "browser_console": br["console"][:20]}
json.dump(out, open(".", "w"), indent=1, ensure_ascii=False)
fails = [r for r in rows if not r["pass"]]
print(json.dumps({"total": len(rows), "all_pass": ok_all, "failures": fails[:10],
                  "self_test_steps": br["self_test"]["steps"],
                  "self_test_errors": br["self_test"]["errors"],
                  "problems": br["self_test"]["problems"][:5]}, indent=1, ensure_ascii=False))
