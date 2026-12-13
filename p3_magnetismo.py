import csv
import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.request import urlopen

import numpy as np


ROOT = Path(__file__).resolve().parent / "preparacion" / "comprobacion-octubre"
ORIGINAL = Path(__file__).resolve().parent / "datos" / "magnetometros"
QUIET = [25, 13, 21, 1, 2]
STATIONS = ("her", "hon", "kak", "sjg")
START = datetime(2024, 10, 1)


def fetch(url, name):
    path = ROOT / name
    if not path.exists():
        with urlopen(url, timeout=90) as response:
            path.write_bytes(response.read())
    return path


def read_iaga(path, day):
    lines = path.read_text(encoding="ascii").splitlines()
    header_index = next(i for i, line in enumerate(lines) if line.startswith("DATE"))
    header = {}
    for line in lines[:header_index]:
        if not line.startswith(" #"):
            header[line[1:24].strip()] = line[24:].split("|")[0].strip()
    rows = [line.split() for line in lines[header_index + 1:] if line.strip()]
    assert len(rows) == 1440, (path, len(rows))
    for minute, row in enumerate(rows):
        assert datetime.fromisoformat(row[0] + "T" + row[1]) == (
            START + timedelta(days=day - 1, minutes=minute)
        ), (path, minute)
        assert int(row[2]) == 274 + day, (path, row[2])
    values = np.array([[float(value) for value in row[3:7]] for row in rows])
    missing = (values >= 99999) | ~np.isfinite(values)
    values[missing] = np.nan
    reported = header["Reported"]
    if reported == "HDZF":
        h = values[:, 0]
    elif reported == "XYZF":
        h = np.hypot(values[:, 0], values[:, 1])
    else:
        raise ValueError(f"Unknown components {reported}: {path}")
    return h, header


def read_dst(path):
    content = path.read_text(encoding="ascii").splitlines()
    assert all(
        line.startswith("DST") or not line.strip() or line.startswith("[Created at ")
        for line in content
    ), f"Unrecognized Dst content: {path}"
    lines = [line for line in content if line.startswith("DST")]
    assert len(lines) == 31, path
    values = []
    status = set()
    for day, line in enumerate(lines, start=1):
        assert line.startswith(f"DST2410*{day:02d}"), (path, day, line[:10])
        assert int(line[16:20]) == 0, "Nonzero base: consult WDC specification"
        row = np.array([int(line[20 + 4*i:24 + 4*i]) for i in range(24)], dtype=float)
        row[row == 9999] = np.nan
        values.extend(row)
        status.add(line[10:16])
    return np.array(values), sorted(status)


def summarize(series, first_day=1, last_day=31):
    offset = (first_day - 1) * 24
    sub = series[offset:last_day * 24]
    valid = np.isfinite(sub)
    assert valid.any(), "No valid hours"
    index = offset + int(np.nanargmin(sub))
    return {
        "valid_hours": int(valid.sum()), "expected_hours": len(sub),
        "minimum_nT": float(series[index]),
        "minimum_interval_UTC": str(START + timedelta(hours=index)),
        "maximum_nT": float(np.nanmax(sub)),
    }


def main():
    qpath = fetch(
        "https://datapub.gfz.de/download/10.5880.Kp.0001/Quiet_Disturbed_Days/QD_days2024.txt",
        "GFZ-QD_days2024.txt",
    )
    qline = next(line for line in qpath.read_text().splitlines() if line.startswith(" Oct 2024"))
    assert [int(value) for value in qline.split()[2:7]] == QUIET
    dst_path = fetch(
        "https://wdc.kugi.kyoto-u.ac.jp/dst_provisional/202410/dst2410.for.request",
        "kyoto-dst-provisional-202410.txt",
    )
    official, official_status = read_dst(dst_path)
    hapi_path = fetch(
        "https://wdc.kugi.kyoto-u.ac.jp/hapi/data?id=hour_dst"
        "&time.min=2024-10-01T00:00:00Z&time.max=2024-11-01T00:00:00Z&format=csv",
        "kyoto-dst-hapi-202410.csv",
    )
    hapi_rows = list(csv.reader(hapi_path.read_text().splitlines()))
    assert len(hapi_rows) == 744
    for index, row in enumerate(hapi_rows):
        assert datetime.fromisoformat(row[0].removesuffix("Z")) == (
            START + timedelta(hours=index, minutes=29, seconds=30)
        )
        assert float(row[1]) == official[index], (index, row, official[index])
        assert int(row[2]) == 10, "Not first-generation provisional Dst"
    original_dst, original_status = read_dst(ORIGINAL / "dst_original_october_2024.txt")
    realtime_path = fetch(
        "https://wdc.kugi.kyoto-u.ac.jp/dst_realtime/202410/dst2410.for.request",
        "kyoto-dst-realtime-202410.txt",
    )
    realtime, realtime_status = read_dst(realtime_path)
    assert np.array_equal(realtime, original_dst, equal_nan=True), "Original no longer matches realtime archive"
    field, baseline, strict_baseline = [], [], []
    station_info, hashes = {}, {}
    for station in STATIONS:
        files = sorted((ORIGINAL / station).glob(f"{station}202410*qmin.min"))
        assert len(files) == 31, (station, len(files))
        monthly = []
        metadata = []
        for day in range(1, 32):
            path = ORIGINAL / station / f"{station}202410{day:02d}qmin.min"
            h, header = read_iaga(path, day)
            monthly.append(h)
            metadata.append(header)
            hashes[str(path.relative_to(ORIGINAL))] = hashlib.sha256(path.read_bytes()).hexdigest()
        monthly = np.array(monthly)
        quiet = monthly[np.array(QUIET) - 1]
        quiet_count = np.isfinite(quiet).sum(axis=0)
        quiet_mean = np.divide(
            np.nansum(quiet, axis=0), quiet_count,
            out=np.full(1440, np.nan), where=quiet_count >= 4,
        )
        station_info[station] = {
            "files": len(files), "minutes": monthly.size,
            "finite_H_minutes": int(np.isfinite(monthly).sum()),
            "missing_H_per_day": (~np.isfinite(monthly)).sum(axis=1).tolist(),
            "minimum_quiet_day_contributors": int(quiet_count.min()),
            "quiet_minutes_missing_any_of_five_days": int((quiet_count != 5).sum()),
            "quiet_minutes_by_contributors": {
                str(i): int((quiet_count == i).sum()) for i in range(6)
            },
            "reported": sorted({row["Reported"] for row in metadata}),
            "data_types": sorted({row["Data Type"] for row in metadata}),
            "latitude": metadata[0]["Geodetic Latitude"],
            "longitude": metadata[0]["Geodetic Longitude"],
        }
        field.append(monthly)
        baseline.append(quiet_mean)
        strict_baseline.append(np.mean(quiet, axis=0))
    field, baseline = np.array(field), np.array(baseline)
    perturbations = field - baseline[:, None, :]
    station_count = np.isfinite(perturbations).sum(axis=0)
    complete_four = station_count == 4
    minute_index = np.mean(perturbations, axis=0).reshape(-1)
    strict_original_index = np.mean(field - np.array(strict_baseline)[:, None, :], axis=0)
    hourly_blocks = minute_index.reshape(-1, 60)
    hourly_count = np.isfinite(hourly_blocks).sum(axis=1)
    hourly = np.divide(
        np.nansum(hourly_blocks, axis=1), hourly_count,
        out=np.full(744, np.nan), where=hourly_count >= 54,
    )
    original_style = np.divide(
        np.nansum(perturbations, axis=0), station_count,
        out=np.full((31, 1440), np.nan), where=station_count > 0,
    )
    varying_count = original_style.reshape(-1, 60)
    varying_n = np.isfinite(varying_count).sum(axis=1)
    varying_hourly = np.divide(
        np.nansum(varying_count, axis=1), varying_n,
        out=np.full(744, np.nan), where=varying_n >= 54,
    )
    paired = np.isfinite(hourly) & np.isfinite(official)
    event = paired.copy()
    event[:7*24] = False
    event[16*24:] = False
    delta = official - original_dst
    result = {
        "checked_UTC": datetime.now(timezone.utc).isoformat(),
        "quiet_days_GFZ_ranked": QUIET, "GFZ_October_line": qline.strip(),
        "station_audit": station_info,
        "student_definition": (
            "Per station, H minus mean five GFZ quiet days at the same UTC minute "
            "(at least 4/5 quiet days required); "
            "unweighted mean only with all four stations; hourly means require >=54/60 minutes."
        ),
        "coverage": {
            "four_station_minutes": int(complete_four.sum()),
            "total_minutes": int(complete_four.size),
            "minimum_station_count": int(station_count.min()),
            "minutes_by_station_count": {
                str(i): int((station_count == i).sum()) for i in range(5)
            },
            "valid_hourly_student": int(np.isfinite(hourly).sum()),
            "event_8_to_16_valid_hourly_student": int(event.sum()),
            "all4_minutes_if_any_quiet_missing_propagated": int(np.isfinite(strict_original_index).sum()),
        },
        "student_month": summarize(hourly),
        "official_month": summarize(official),
        "student_8_to_16": summarize(hourly, 8, 16),
        "official_8_to_16": summarize(official, 8, 16),
        "original_file_status_field": original_status,
        "downloaded_official_status_field": official_status,
        "HAPI_comparison": "All 744 provisional values match; centers at HH:29:30 UTC, versionCode 10",
        "original_matches_downloaded_realtime_values": True,
        "official_revisions": {
            "hours_changed": int((np.isfinite(delta) & (delta != 0)).sum()),
            "max_abs_revision_nT": float(np.nanmax(abs(delta))),
            "original_month_minimum_nT": float(np.nanmin(original_dst)),
            "downloaded_month_minimum_nT": float(np.nanmin(official)),
        },
        "comparison_8_to_16": {
            "mean_student_minus_official_nT": float(np.mean(hourly[event] - official[event])),
            "RMSE_nT": float(np.sqrt(np.mean((hourly[event] - official[event])**2))),
            "correlation": float(np.corrcoef(hourly[event], official[event])[0, 1]),
        },
        "caution": (
            "These metrics assess feasibility, not a fit. The student index is not official Dst. "
            "8 October is among the five disturbed days and is NOT a quiet baseline."
        ),
    }
    with (ROOT / "dst-comparacion-horaria.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(("UTC_interval_start", "student_all4_nT", "minutes_all4",
                         "student_variable_station_count_nT", "Dst_provisional_nT", "Dst_original_nT"))
        for index in range(744):
            writer.writerow((str(START + timedelta(hours=index)), hourly[index], hourly_count[index],
                             varying_hourly[index], official[index], original_dst[index]))
    (ROOT / "magnetometros-resumen.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    (ROOT / "magnetometros-originales-sha256.json").write_text(
        json.dumps(hashes, indent=2), encoding="utf-8"
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
