"""Worker functions for Problem Set 3 (ERA5 2020, China region).

Imported by the notebook and by parallel child processes (Windows spawn mode
requires module-level functions for pickling). One call = one daily file ->
small reduced quantities only.
"""

import numpy as np
import netCDF4

TOL = 0.05            # half-cell tolerance for the regional subset bounds


def time_units(nc):
    v = nc["valid_time"]
    return v.units if "units" in v.ncattrs() else "seconds since 1970-01-01"


def read_hours(nc):
    tv = netCDF4.num2date(nc["valid_time"][:], time_units(nc),
                          only_use_cftime_datetimes=False)
    return np.array([t.hour for t in tv]), tv[0]


def region_mean(field, cosw):
    """NaN-safe cos(lat)-weighted regional mean of (T, lat, lon) -> (T,)."""
    good = np.isfinite(field)
    num = np.where(good, field * cosw, 0.0).sum(axis=(1, 2))
    den = np.where(good, cosw, 0.0).sum(axis=(1, 2))
    return num / den


def land_subset_indices(la, lo):
    ia = np.where((la >= 20 - TOL) & (la <= 45 + TOL))[0]
    io = np.where((lo >= 95 - TOL) & (lo <= 130 + TOL))[0]
    return slice(ia.min(), ia.max() + 1), slice(io.min(), io.max() + 1)


def process_land(f):
    """One daily ERA5-Land file -> small derived quantities."""
    with netCDF4.Dataset(f) as nc:
        la = np.asarray(nc["latitude"][:])
        lo = np.asarray(nc["longitude"][:])
        sla, slo = land_subset_indices(la, lo)
        lat = la[sla]
        lon = lo[slo]
        t2m = np.ma.filled(nc["t2m"][:, sla, slo], np.nan).astype(np.float64)
        u10 = np.ma.filled(nc["u10"][:, sla, slo], np.nan).astype(np.float64)
        v10 = np.ma.filled(nc["v10"][:, sla, slo], np.nan).astype(np.float64)
        hrs, d0 = read_hours(nc)

    cosw = np.cos(np.deg2rad(lat))[None, :, None]
    date = np.datetime64(d0.isoformat(), "D")
    mon = date.astype("datetime64[M]").astype(int) % 12 + 1

    reg_hr = region_mean(t2m, cosw)                       # (24,) hourly reg mean
    dm = np.nanmean(t2m, axis=0)                          # (lat, lon) daily field
    finite = np.isfinite(dm)
    dm_sum = np.where(finite, dm, 0.0).astype(np.float32)
    dm_cnt = finite.astype(np.uint8)

    lon_idx = np.where((lon >= 100 - TOL) & (lon <= 125 + TOL))[0]
    hov_row = np.nanmean(dm[:, lon_idx], axis=1).astype(np.float32)  # (lat,)

    dsum = np.zeros(24)
    dcnt = np.zeros(24)
    for h in range(24):
        sel = hrs == h
        dsum[h] = reg_hr[sel].sum()
        dcnt[h] = sel.sum()

    wind = np.empty(0)
    if mon in (1, 7) and date.item().day in range(10, 17):
        spd = np.sqrt(u10 ** 2 + v10 ** 2)[:, ::2, ::2]
        wind = spd[np.isfinite(spd)]

    return dict(date=date, mon=mon, reg_hr=reg_hr.astype(np.float32),
                reg_daily=np.float32(reg_hr.mean()), dm_sum=dm_sum,
                dm_cnt=dm_cnt, hov=hov_row, dsum=dsum, dcnt=dcnt, wind=wind,
                lat=lat, lon=lon)


def process_tcwv(f):
    """One daily single-level file -> (date, daily regional-mean TCWV)."""
    with netCDF4.Dataset(f) as nc:
        tcwv = np.ma.filled(nc["tcwv"][:], np.nan).astype(np.float64)
        la = np.asarray(nc["latitude"][:])
        _, d0 = read_hours(nc)
    cosw = np.cos(np.deg2rad(la))[None, :, None]
    return np.datetime64(d0.isoformat(), "D"), np.float32(region_mean(tcwv, cosw).mean())
