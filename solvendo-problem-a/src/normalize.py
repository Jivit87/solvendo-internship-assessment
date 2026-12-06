"""Field normalisation: names, cities, dates. Pure functions, stdlib only."""
import re
import unicodedata

# Legal-form words carry little identity; dropped from the name "core".
LEGAL = {
    "limited", "ltd", "private", "pvt", "llc", "plc", "sa", "sarl", "fze", "kk", "ag", "gmbh", "inc",
    "incorporated", "corporation", "corp", "bv", "nv", "ltda", "aktiengesellschaft", "kabushiki",
    "kaisha", "co", "company", "lc", "pte", "and",
}
# Abbreviations seen in true pairs (A1 analysis) -> canonical long form.
ABBREV = {
    "bros": "brothers", "intl": "international", "pharma": "pharmaceuticals", "tech": "technologies",
    "infra": "infrastructure", "inds": "industries", "ent": "enterprises", "elec": "electronics",
    "os": "overseas", "natl": "national", "mfg": "manufacturing", "grp": "group",
}


def _ascii(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()


def name_tokens(name):
    """Lower-case, join dotted abbreviations (S.A. -> sa), expand abbreviations, drop legal forms."""
    s = _ascii(name or "").lower().replace("&", " and ").replace("o/s", "overseas")
    s = re.sub(r"[.'’]", "", s)             # L.L.C. -> llc, Pte. -> pte
    s = re.sub(r"[^a-z0-9]+", " ", s)
    toks = [ABBREV.get(t, t) for t in s.split()]
    return [t for t in toks if t not in LEGAL]


def trigrams(s):
    s = f"  {s} "
    return frozenset(s[i:i + 3] for i in range(len(s) - 2))


def city_norm(city, address=""):
    """City, falling back to the last comma-part of address_line ('241 Industrial Estate, Tokyo')."""
    c = city or (address.rsplit(",", 1)[-1] if "," in (address or "") else "")
    return re.sub(r"[^a-z]", "", _ascii(c).lower())


def city_compat(c1, c2):
    """1 match, -1 conflict, 0 unknown. Prefix rule handles SIN/Singapore, MUN/Munchen."""
    if not c1 or not c2:
        return 0
    short, long_ = sorted((c1, c2), key=len)
    return 1 if len(short) >= 3 and long_.startswith(short) else -1


_MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}


def parse_date(s):
    """-> (year or None, frozenset of (month, day) readings). DD/MM vs MM/DD stays ambiguous."""
    s = (s or "").strip().lower()
    if re.fullmatch(r"\d{4}", s):
        return int(s), frozenset()
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return int(m[1]), frozenset({(int(m[2]), int(m[3]))})
    m = re.fullmatch(r"(\d{1,2})[/-](\d{1,2})[/-](\d{4})", s)
    if m:
        x, y = int(m[1]), int(m[2])
        return int(m[3]), frozenset({(y, x), (x, y)})   # (month, day) under either reading
    m = re.fullmatch(r"(\d{1,2}) ([a-z]{3})[a-z]* (\d{4})", s)
    if m and m[2] in _MONTHS:
        return int(m[3]), frozenset({(_MONTHS[m[2]], int(m[1]))})
    return None, frozenset()


def date_compat(d1, d2):
    """2 full date compatible, 1 same year only, -1 conflict, 0 unknown."""
    (y1, md1), (y2, md2) = d1, d2
    if y1 is None or y2 is None:
        return 0
    if y1 != y2:
        return -1
    if md1 and md2:
        return 2 if md1 & md2 else -1
    return 1
