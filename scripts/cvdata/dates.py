"""Dates used in data/*.json, and their display formats.

Two input formats:
* "MM/YYYY"     - month precision (every section)
* "DD/MM/YYYY"  - day precision (sections whose model uses FlexDate, e.g.
                  presentations and training; "MM/YYYY" is still accepted
                  there when the exact days are not known)

The same display rules are implemented in Lua for the PDF
(commons/lua_data_loader.tex: month_column / day_range) - keep them in sync.
"""

import re
from datetime import date

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

_DAY_RE = re.compile(r"^(\d{2})/(\d{2})/(\d{4})$")
_MONTH_RE = re.compile(r"^(\d{2})/(\d{4})$")


def parse(s: str) -> tuple[int, int, int | None]:
    """ "10/11/2026" -> (2026, 11, 10);  "11/2026" -> (2026, 11, None)."""
    m = _DAY_RE.match(s)
    if m:
        d, mo, y = (int(x) for x in m.groups())
        date(y, mo, d)  # raises ValueError for impossible dates (31/02/2026)
        return y, mo, d
    m = _MONTH_RE.match(s)
    if m:
        mo, y = (int(x) for x in m.groups())
        if not 1 <= mo <= 12:
            raise ValueError(f"month out of range in {s!r}")
        return y, mo, None
    raise ValueError(f'{s!r} is neither "DD/MM/YYYY" nor "MM/YYYY"')


def sort_key(s: str) -> tuple[int, int, int]:
    y, mo, d = parse(s)
    return y, mo, d or 0


def to_iso(s: str) -> str:
    """ "10/11/2026" -> "2026-11-10";  "11/2026" -> "2026-11-01" (JSON Resume dates)."""
    y, mo, d = parse(s)
    return f"{y:04d}-{mo:02d}-{d or 1:02d}"


def day_range(start: str, end: str | None = None, dash: str = "–") -> str | None:
    """Human-readable day range, or None if the dates have no day precision:
    "10 Nov 2026", "10–12 Nov 2026", "30 Nov – 4 Dec 2026", "28 Dec 2026 – 2 Jan 2027"."""
    y1, m1, d1 = parse(start)
    if d1 is None:
        return None
    y2, m2, d2 = parse(end) if end else (y1, m1, d1)
    if (y1, m1, d1) == (y2, m2, d2):
        return f"{d1} {MONTHS[m1 - 1]} {y1}"
    if (y1, m1) == (y2, m2):
        return f"{d1}{dash}{d2} {MONTHS[m1 - 1]} {y1}"
    if y1 == y2:
        return f"{d1} {MONTHS[m1 - 1]} {dash} {d2} {MONTHS[m2 - 1]} {y1}"
    return f"{d1} {MONTHS[m1 - 1]} {y1} {dash} {d2} {MONTHS[m2 - 1]} {y2}"
