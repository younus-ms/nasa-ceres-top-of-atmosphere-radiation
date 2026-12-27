#!/usr/bin/env python3
"""Build the documented summary snapshot for the CERES TOA radiation project.

Reads the seven obs4MIPs CERES-EBAF-4-2-1 NetCDF files (monthly, 1x1 degree,
2000-03..2025-09) and writes snapshot.json. No value is interpolated: every
mean is computed from cells that exist, and partial years are flagged.
"""
import json, math, os
import h5py
import numpy as np

DATA = "/tmp/ceres"
VARS = ["rsdt", "rsut", "rlut", "rsutcs", "rlutcs"]
UNITS = "W m-2"
ALBEDO_MIN_RSDT = 20.0     # albedo is undefined in polar night

def load(var):
    with h5py.File(os.path.join(DATA, var + ".nc"), "r") as f:
        a = f[var][:].astype("float64")
        lat = f["lat"][:]; lon = f["lon"][:]; t = f["time"][:]
        tunits = f["time"].attrs["units"].decode()
    a[a > 1e19] = np.nan
    return a, lat, lon, t, tunits

a0, lat, lon, tdays, tunits = load("rsdt")
assert tunits.startswith("days since 2000-03-01"), tunits
MONTHS = []
for i in range(len(tdays)):
    k = 2000 * 12 + 2 + i
    MONTHS.append((k // 12, k % 12 + 1))
NM = len(MONTHS)
data = {v: load(v)[0] for v in VARS}
for v in VARS:
    assert data[v].shape == (NM, 180, 360), (v, data[v].shape)
    assert not np.isnan(data[v]).any(), v

lat_c, lon_c = lat, lon
W = np.cos(np.deg2rad(lat_c))
AREA_W = np.repeat(W[:, None], 360, axis=1)

def sel_box(lat0, lat1, lon0, lon1):
    lon0 %= 360.0; lon1 %= 360.0
    li = np.where((lat_c >= lat0) & (lat_c <= lat1))[0]
    if lon0 <= lon1:
        oi = np.where((lon_c >= lon0) & (lon_c <= lon1))[0]
    else:
        oi = np.where((lon_c >= lon0) | (lon_c <= lon1))[0]
    return li, oi

def box_series(lat0, lat1, lon0, lon1, var):
    li, oi = sel_box(lat0, lat1, lon0, lon1)
    sub = data[var][:, li[:, None], oi]
    w = np.broadcast_to(np.repeat(W[li][:, None], len(oi), axis=1), sub.shape)
    ok = ~np.isnan(sub)
    num = np.where(ok, sub, 0.0) * w
    den = np.where(ok, w, 0.0)
    tot = den.sum(axis=(1, 2))
    out = np.where(tot > 0, num.sum(axis=(1, 2)) / np.where(tot > 0, tot, 1.0), np.nan)
    return out, len(li) * len(oi)

REGIONS = [
    ("egypt", "مصر", "Egypt", 22.0, 31.7, 24.7, 36.9, "focus"),
    ("libya", "ليبيا", "Libya", 19.5, 33.2, 9.3, 25.2, "neighbour"),
    ("sudan", "السودان", "Sudan", 8.7, 22.2, 21.8, 38.6, "neighbour"),
    ("saudi", "السعودية", "Saudi Arabia", 16.3, 32.2, 34.5, 55.7, "neighbour"),
    ("jordan", "الأردن", "Jordan", 29.2, 33.4, 34.9, 39.3, "neighbour"),
    ("israel_palestine", "إسرائيل وفلسطين", "Israel and Palestine", 29.4, 33.3, 34.2, 35.9, "neighbour"),
    ("lebanon", "لبنان", "Lebanon", 33.0, 34.7, 35.1, 36.6, "neighbour"),
    ("syria", "سوريا", "Syria", 32.3, 37.3, 35.7, 42.4, "neighbour"),
    ("iraq", "العراق", "Iraq", 29.1, 37.4, 38.8, 48.6, "neighbour"),
    ("turkey", "تركيا", "Turkey", 35.8, 42.1, 25.6, 44.8, "neighbour"),
    ("greece", "اليونان", "Greece", 34.8, 41.8, 19.6, 28.2, "neighbour"),
    ("cyprus", "قبرص", "Cyprus", 34.5, 35.7, 32.2, 34.6, "neighbour"),
    ("algeria", "الجزائر", "Algeria", 18.9, 37.1, -8.7, 12.0, "neighbour"),
    ("tunisia", "تونس", "Tunisia", 30.2, 37.5, 7.5, 11.6, "neighbour"),
    ("morocco", "المغرب", "Morocco", 27.6, 35.9, -13.2, -1.0, "neighbour"),
    ("chad", "تشاد", "Chad", 7.4, 23.4, 13.5, 24.0, "neighbour"),
    ("niger", "النيجر", "Niger", 11.7, 23.5, 0.2, 16.0, "neighbour"),
    ("ethiopia", "إثيوبيا", "Ethiopia", 3.4, 14.9, 32.9, 48.0, "neighbour"),
    ("eritrea", "إريتريا", "Eritrea", 12.4, 18.0, 36.4, 43.1, "neighbour"),
    ("sahara_core", "قلب الصحراء الكبرى", "Sahara core", 20.0, 28.0, -10.0, 30.0, "reference"),
    ("sahel", "الساحل", "Sahel", 12.0, 17.0, -16.0, 30.0, "reference"),
    ("mediterranean_sea", "البحر المتوسط", "Mediterranean Sea", 31.0, 45.0, 0.0, 36.0, "reference"),
    ("red_sea", "البحر الأحمر", "Red Sea", 13.0, 28.0, 33.0, 43.5, "reference"),
    ("arabian_sea", "بحر العرب", "Arabian Sea", 5.0, 22.0, 50.0, 72.0, "reference"),
    ("amazon", "حوض الأمازون", "Amazon basin", -14.0, 4.0, -74.0, -48.0, "reference"),
    ("congo", "حوض الكونغو", "Congo basin", -10.0, 4.0, 12.0, 30.0, "reference"),
    ("pacific_warm_pool", "المحيط الهادئ الغربي الدافئ", "Western Pacific warm pool", -12.0, 12.0, 140.0, 180.0, "reference"),
    ("eastern_pacific", "شرق المحيط الهادئ", "Eastern equatorial Pacific", -12.0, 12.0, -140.0, -90.0, "reference"),
    ("atlantic_itcz", "منطقة التقارب الأطلسية", "Atlantic ITCZ", 0.0, 12.0, -40.0, -10.0, "reference"),
    ("tibet", "هضبة التبت", "Tibetan Plateau", 28.0, 38.0, 78.0, 100.0, "reference"),
    ("arctic_ocean", "المحيط المتجمد الشمالي", "Arctic Ocean (70-90N)", 70.0, 89.5, 0.0, 359.5, "reference"),
    ("antarctica", "القارة القطبية الجنوبية", "Antarctica (70-90S)", -89.5, -70.0, 0.0, 359.5, "reference"),
    ("tropics", "المناطق المدارية", "Tropics (23.5S-23.5N)", -23.5, 23.5, 0.0, 359.5, "reference"),
    ("globe", "الكرة الأرضية", "Whole globe", -89.5, 89.5, 0.0, 359.5, "reference"),
]
CLIMVARS = ["rsdt", "rsut", "rlut", "net", "albedo", "cre_sw", "cre_lw", "cre_net", "abs_sw"]

def derive(s):
    s["net"] = [round(s["rsdt"][i] - s["rsut"][i] - s["rlut"][i], 2) for i in range(NM)]
    s["albedo"] = [round(s["rsut"][i] / s["rsdt"][i], 4) if s["rsdt"][i] >= ALBEDO_MIN_RSDT else None for i in range(NM)]
    s["cre_sw"] = [round(s["rsutcs"][i] - s["rsut"][i], 2) for i in range(NM)]
    s["cre_lw"] = [round(s["rlutcs"][i] - s["rlut"][i], 2) for i in range(NM)]
    s["cre_net"] = [round(s["cre_sw"][i] + s["cre_lw"][i], 2) for i in range(NM)]
    s["abs_sw"] = [round(s["rsdt"][i] - s["rsut"][i], 2) for i in range(NM)]
    return s

years = sorted({y for y, m in MONTHS})
def year_months(y):
    return [i for i, (yy, mm) in enumerate(MONTHS) if yy == y]
full_years = [y for y in years if len(year_months(y)) == 12]
partial_years = [y for y in years if len(year_months(y)) != 12]

def annual_mean(series):
    out = {}
    for y in years:
        vals = [series[i] for i in year_months(y) if series[i] is not None]
        out[y] = round(float(np.mean(vals)), 2) if vals else None
    return out

def annual_ratio(ratio_series, num, den):
    """Annual albedo as sum(rsut)/sum(rsdt) over the year's sunlit months."""
    out = {}
    for y in years:
        idx = [i for i in year_months(y) if ratio_series[i] is not None]
        if idx:
            n = sum(num[i] for i in idx); d = sum(den[i] for i in idx)
            out[y] = round(n / d, 4) if d > 0 else None
        else:
            out[y] = None
    return out

def linfit(vals, xs):
    pairs = [(x, v) for x, v in zip(xs, vals) if v is not None]
    if len(pairs) < 3:
        return None
    x = np.array([p[0] for p in pairs], dtype="float64"); y = np.array([p[1] for p in pairs], dtype="float64")
    xm, ym = x.mean(), y.mean()
    slope = ((x - xm) * (y - ym)).sum() / ((x - xm) ** 2).sum()
    pred = ym + slope * (x - xm)
    ss_res = ((y - pred) ** 2).sum(); ss_tot = ((y - ym) ** 2).sum()
    return {"slope_per_decade": round(float(slope * 10), 3),
            "r2": round(float(1 - ss_res / ss_tot), 3) if ss_tot > 0 else None, "n": len(pairs)}

def finish(entry):
    """Add annual means, monthly climatology and trends to a series holder."""
    s = entry["series"]
    entry["annual"] = {v: annual_mean(s[v]) for v in CLIMVARS if v != "albedo"}
    entry["annual"]["albedo"] = annual_ratio(s["albedo"], s["rsut"], s["rsdt"])
    entry["clim12"] = {}
    for v in CLIMVARS + ["rsutcs", "rlutcs"]:
        c = []
        for m in range(1, 13):
            vals = [s[v][i] for i, (y, mm) in enumerate(MONTHS) if mm == m and s[v][i] is not None]
            c.append(round(float(np.mean(vals)), 2) if vals else None)
        entry["clim12"][v] = c
    entry["trend"] = {v: linfit([entry["annual"][v].get(y) for y in full_years], full_years)
                      for v in ["rsdt", "rsut", "rlut", "net", "albedo", "cre_net"]}
    entry["sunlit_months"] = sum(1 for x in s["albedo"] if x is not None)
    return entry

regions = {}
for key, ar, en, la0, la1, lo0, lo1, kind in REGIONS:
    series = {}; ncells = 0
    for v in VARS:
        ser, nc = box_series(la0, la1, lo0, lo1, v)
        series[v] = [round(float(x), 2) for x in ser]
        ncells = nc
    entry = {"key": key, "ar": ar, "en": en, "lat": [la0, la1], "lon": [lo0, lo1],
             "kind": kind, "cells": ncells, "series": derive(series)}
    regions[key] = finish(entry)

ZONES = [(-90, -60), (-60, -30), (-30, 0), (0, 30), (30, 60), (60, 90)]
zones = []
for la0, la1 in ZONES:
    s = {}
    for v in VARS:
        ser, nc = box_series(la0, la1, 0.0, 359.5, v)
        s[v] = [round(float(x), 2) for x in ser]
    z = {"lat": [la0, la1], "en": (f"{abs(la0)}S-{abs(la1)}S" if la1 <= 0 else (f"{la0}N-{la1}N" if la0 >= 0 else f"{abs(la0)}S-{la1}N")), "series": derive(s)}
    zones.append(finish(z))

globe = {"series": {}}
for v in VARS:
    ser, nc = box_series(-89.5, 89.5, 0.0, 359.5, v)
    globe["series"][v] = [round(float(x), 2) for x in ser]
globe["series"] = derive(globe["series"])
globe = finish(globe)

def regrid2(field):
    return np.nanmean(field[:180, :360].reshape(90, 2, 180, 2), axis=(1, 3))

clim1 = {v: np.nanmean(data[v], axis=0) for v in VARS}
clim2 = {v: np.round(regrid2(clim1[v]), 1) for v in VARS}
net1 = clim1["rsdt"] - clim1["rsut"] - clim1["rlut"]
net2 = np.round(regrid2(net1), 1)
albedo1 = np.where(clim1["rsdt"] >= ALBEDO_MIN_RSDT, clim1["rsut"] / np.where(clim1["rsdt"] >= ALBEDO_MIN_RSDT, clim1["rsdt"], 1), np.nan)
albedo2 = np.round(regrid2(albedo1), 3)

ann = {v: {y: np.nanmean(data[v][year_months(y), :, :], axis=0) for y in years} for v in VARS}
def trend_map(var):
    x = np.array(full_years, dtype="float64"); x = x - x.mean()
    stack = np.stack([ann[var][y] for y in full_years])
    return np.tensordot(x, stack, axes=(0, 0)) / (x ** 2).sum() * 10.0

trend2 = {v: np.round(regrid2(trend_map(v)), 2) for v in ["rsdt", "rsut", "rlut"]}
trend2["net"] = np.round(regrid2(trend_map("rsdt") - trend_map("rsut") - trend_map("rlut")), 2)

def pack_map(arr):
    return [[None if (isinstance(x, float) and math.isnan(x)) else float(x) for x in row] for row in arr]

def extremes(field, n=10, mode="max"):
    flat = field.reshape(-1)
    filled = np.where(np.isnan(flat), -np.inf if mode == "max" else np.inf, flat)
    idx = np.argsort(filled)[::-1] if mode == "max" else np.argsort(filled)
    out = []
    for k in idx[:n]:
        if not np.isfinite(flat[k]):
            break
        out.append({"lat": float(lat_c[k // 360]), "lon": float(lon_c[k % 360]), "value": round(float(flat[k]), 3)})
    return out

ext = {
    "albedo_max": extremes(albedo1, 10, "max"),
    "albedo_min": extremes(albedo1, 10, "min"),
    "rlut_max": extremes(clim1["rlut"], 10, "max"),
    "rlut_min": extremes(clim1["rlut"], 10, "min"),
    "net_max": extremes(net1, 10, "max"),
    "net_min": extremes(net1, 10, "min"),
    "rsut_max": extremes(clim1["rsut"], 10, "max"),
}

checks = {"n_months": NM, "first": MONTHS[0], "last": MONTHS[-1], "full_years": full_years,
          "partial_years": partial_years,
          "g_rsdt": round(float(np.mean(globe["series"]["rsdt"])), 2),
          "g_rsut": round(float(np.mean(globe["series"]["rsut"])), 2),
          "g_rlut": round(float(np.mean(globe["series"]["rlut"])), 2),
          "g_net": round(float(np.mean(globe["series"]["net"])), 3),
          "egypt_net": round(float(np.mean(regions["egypt"]["series"]["net"])), 2)}

snapshot = {
    "meta": {
        "product": "CERES EBAF-TOA Edition 4.2.1 (obs4MIPs CMORised), monthly, 1 x 1 degree",
        "institution": "NASA-LaRC / NASA-GISS, distributed through ESGF obs4MIPs",
        "doi": "10.5067/TERRA-AQUA-NOAA20/CERES/EBAF_L3B004.2.1",
        "license": ("Data in these files produced by NASA-LaRC are licensed under a Creative Commons Attribution 4.0 "
                    "International License (https://creativecommons.org/licenses/by/4.0/). Use of the data must be "
                    "acknowledged following guidelines found at https://ceres.larc.nasa.gov/."),
        "license_note": ("CC BY 4.0 allows commercial use with attribution. The NASA Open Data Portal page for the "
                         "assigned ES-9 product states the US Government Works licence (public domain, "
                         "https://www.usa.gov/government-works)."),
        "download_date": "2026-12-26",
        "version": "v20260220 (source_data_retrieval_date 20260130; source_version_number 4.2.1)",
        "grid": "1.0 degree latitude x 1.0 degree longitude; 180 x 360 cells; cell centres at .5 degree",
        "weighting": "cos(latitude) area weight for every cell, applied once per month",
        "months": NM,
        "vars": {
            "rsdt": {"ar": "الإشعاع الشمسي الوارد عند قمة الغلاف الجوي", "en": "TOA incoming shortwave radiation", "units": UNITS},
            "rsut": {"ar": "الإشعاع الشمسي المنعكس (السماء الكاملة)", "en": "TOA outgoing shortwave, all-sky", "units": UNITS},
            "rlut": {"ar": "الإشعاع الأرضي الصاعد (السماء الكاملة)", "en": "TOA outgoing longwave, all-sky", "units": UNITS},
            "rsutcs": {"ar": "الإشعاع الشمسي المنعكس (سماء صافية)", "en": "TOA outgoing shortwave, clear-sky", "units": UNITS},
            "rlutcs": {"ar": "الإشعاع الأرضي الصاعد (سماء صافية)", "en": "TOA outgoing longwave, clear-sky", "units": UNITS},
            "net": {"ar": "صافي التوازن الإشعاعي", "en": "Net TOA balance (rsdt - rsut - rlut)", "units": UNITS},
            "albedo": {"ar": "البياض الكوكبي", "en": "Planetary albedo (rsut / rsdt)", "units": "1"},
            "cre_sw": {"ar": "أثر السحاب على الموجات القصيرة", "en": "Cloud effect, shortwave (rsutcs - rsut)", "units": UNITS},
            "cre_lw": {"ar": "أثر السحاب على الموجات الطويلة", "en": "Cloud effect, longwave (rlutcs - rlut)", "units": UNITS},
            "cre_net": {"ar": "أثر السحاب الصافي", "en": "Net cloud radiative effect", "units": UNITS},
        },
    },
    "months": [f"{y:04d}-{m:02d}" for y, m in MONTHS],
    "years": years, "full_years": full_years, "partial_years": partial_years,
    "regions": regions, "zones": zones, "globe": globe,
    "maps": {"lat2": [round(float(x), 1) for x in (lat_c[0::2] + lat_c[1::2]) / 2],
             "lon2": [round(float(x), 1) for x in (lon_c[0::2] + lon_c[1::2]) / 2],
             "clim": {v: pack_map(clim2[v]) for v in VARS},
             "net": pack_map(net2), "albedo": pack_map(albedo2),
             "trend": {v: pack_map(trend2[v]) for v in ["rsdt", "rsut", "rlut", "net"]}},
    "extremes": ext, "checks": checks,
}

def sanitize(o):
    if isinstance(o, float):
        return None if (math.isnan(o) or math.isinf(o)) else o
    if isinstance(o, dict):
        return {k: sanitize(v) for k, v in o.items()}
    if isinstance(o, list):
        return [sanitize(v) for v in o]
    return o

snapshot = sanitize(snapshot)
out = "."
json.dump(snapshot, open(out, "w"), separators=(",", ":"), allow_nan=False)
print(json.dumps(checks, indent=1))
print("regions:", len(regions), "bytes:", os.path.getsize(out))
