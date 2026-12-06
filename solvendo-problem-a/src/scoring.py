"""Pairwise similarity: name similarity plus evidence from city, date, jurisdiction."""
from config import CFG
from normalize import city_compat, date_compat


def within1(s, t):
    """Edit distance <= 1 (substitution, insert/delete, adjacent transposition)."""
    if s == t:
        return True
    if abs(len(s) - len(t)) > 1:
        return False
    if len(s) == len(t):
        d = [i for i in range(len(s)) if s[i] != t[i]]
        return len(d) == 1 or (len(d) == 2 and d[1] == d[0] + 1 and s[d[0]] == t[d[1]] and s[d[1]] == t[d[0]])
    s, t = (s, t) if len(s) < len(t) else (t, s)
    i = 0
    while i < len(s) and s[i] == t[i]:
        i += 1
    return s[i:] == t[i + 1:]


def _match_token(t, wb):
    if t in wb:
        return t
    for u in wb:
        if CFG["typo"] and len(t) >= 5 and len(u) >= 5 and within1(t, u):
            return u
        if CFG["prefix"] and min(len(t), len(u)) >= 3 and (u.startswith(t) or t.startswith(u)):
            return u
    return None


def name_sim(a, b):
    """Mean of (weighted) token Jaccard and character-trigram Dice on the name cores (0..1)."""
    wa, wb = a["w"], b["w"]
    if not wa or not wb:
        return 0.0
    used, inter = set(), 0.0
    for t, w in wa.items():
        m = _match_token(t, wb)
        if m and m not in used:
            used.add(m)
            inter += (w + wb[m]) / 2
    jac = inter / (sum(wa.values()) + sum(wb.values()) - inter)
    ga, gb = a["grams"], b["grams"]
    dice = 2 * len(ga & gb) / (len(ga) + len(gb))
    return 0.5 * jac + 0.5 * dice


def score(a, b):
    """Return a score (higher = more likely same company) or None to reject outright."""
    if a["ref"] and a["ref"] == b["ref"]:
        return 10.0                                   # registry_ref match: A1 showed 142/142 correct
    if a["jur"] and b["jur"] and a["jur"] != b["jur"]:
        return None                                   # jurisdiction agreed 100% in true pairs
    s = name_sim(a, b)
    c = city_compat(a["city"], b["city"])
    d = date_compat(a["date"], b["date"])
    s += (0.10 if c == 1 else -CFG["city_pen"] if c == -1 else 0.0)
    s += {2: 0.15, 1: 0.05, 0: 0.0, -1: -CFG["date_pen"]}[d]
    if c == 1 and d == 2:
        s += CFG["geo_bonus"]                         # same city + same full date: strong non-name evidence
    return s
