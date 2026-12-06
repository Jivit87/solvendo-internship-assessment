"""Candidate generation: avoid the 50k x 50k comparison by indexing B on cheap keys."""
from collections import defaultdict

from config import CFG

MAX_POSTING = 300   # keys shared by more rows than this are too generic to block on


def keys_for(tokens):
    """6-char token prefixes: robust to truncations/typos at the tail of a word."""
    return {t[:6] for t in tokens}


def geo_keys(row):
    """(city prefix, year, month, day) per date reading; only for rows with a city and a full date."""
    year, mds = row["date"]
    if not row["city"] or year is None:
        return ()
    return [(row["city"][:3], year, md) for md in mds]


class BIndex:
    def __init__(self, rows):
        self.by_key = defaultdict(list)
        self.by_ref = defaultdict(list)
        self.by_geo = defaultdict(list)
        for i, r in enumerate(rows):
            for k in keys_for(r["tokens"]):
                self.by_key[k].append(i)
            if CFG["geo"]:
                for k in geo_keys(r):
                    self.by_geo[k].append(i)
            if r["ref"]:
                self.by_ref[r["ref"]].append(i)

    def candidates(self, row):
        out = set(self.by_ref.get(row["ref"], ())) if row["ref"] else set()
        for k in keys_for(row["tokens"]):
            p = self.by_key.get(k, ())
            if len(p) <= MAX_POSTING:
                out.update(p)
        if CFG["geo"]:
            for k in geo_keys(row):
                p = self.by_geo.get(k, ())
                if len(p) <= MAX_POSTING:
                    out.update(p)
        return out
