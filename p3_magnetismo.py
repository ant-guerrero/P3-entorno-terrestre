from datetime import datetime, timedelta

import numpy as np


START = datetime(2024, 10, 1)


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
