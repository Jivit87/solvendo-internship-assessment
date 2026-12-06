"""Feature flags so each improvement can be switched on/off and measured on its own."""
CFG = {
    "idf": False,        # weight name tokens by rarity (brand token >> 'group')
    "typo": True,       # tokens within edit distance 1 count as equal
    "geo": True,        # second block on (city, date) for renamed / empty-name companies
    "prefix": True,     # token that is a >=3-char prefix of another counts as equal (truncations)
    "city_pen": 0.30,    # score change per city conflict (A2 baseline: 0.10)
    "date_pen": 0.40,    # penalty for conflicting dates (A2 baseline: 0.25)
    "geo_bonus": 0.40,    # score added when city AND full date agree
}
