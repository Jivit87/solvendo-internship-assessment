#!/usr/bin/env python3
"""Builds answers.json and claims_check.json from the verdict table below (all evidence is in B1/B2 notes).
    python3 -I research/build_answers.py        (run from solvendo-problem-b/)
Brier (as defined in the brief): confidence c goes on the chosen verdict, the remaining 1-c is split equally
between the other two verdicts; score = sum of squared errors over the 3 verdicts; lower is better."""
import json
import os

UNTC = "https://treaties.un.org/Pages/ViewDetails.aspx?src=TREATY&mtdsg_no="
TPNW = UNTC + "XXVI-9&chapter=26&clang=_en"
ATT = UNTC + "XXVI-8&chapter=26&clang=_en"
BBNJ = UNTC + "XXI-10&chapter=21&clang=_en"
PARIS = UNTC + "XXVII-7-d&chapter=27&clang=_en"
ROME = UNTC + "XVIII-10&chapter=18&clang=_en"
WTO = "https://www.wto.org/english/thewto_e/whatis_e/tif_e/org6_e.htm"
NATO = "https://www.nato.int/en/about-us/organization/nato-member-countries"
S, C, U = "supported", "contradicted", "unverifiable"

# id, verdict, confidence, primary_source, one-line reasoning
T = [
 ("c-01", S, 0.97, BBNJ, "UNTC BBNJ status: 'Entry into force: 17 January 2026, in accordance with article 68(1)'."),
 ("c-02", C, 0.97, WTO, "WTO members page: '166 members since 30 August 2024', not 164."),
 ("c-03", S, 0.96, NATO, "NATO: Sweden 'deposited its Instrument of Accession ... on 7 March 2024 ... becoming NATO's 32nd member country'."),
 ("c-04", U, 0.90, "No official document found: stated source is regional press; an internal government legal assessment is not published.", "An internal legal assessment is not in any public official record, so it can be neither confirmed nor refuted."),
 ("c-05", C, 0.97, ROME, "UNTC Rome Statute: 'Signatories : 137. Parties : 125.' The claim confuses signatories with parties."),
 ("c-06", S, 0.97, NATO, "NATO: 'created by 12 countries ... on 4 April 1949'; Treaty page: 'signed on 4 April, 1949'."),
 ("c-07", C, 0.88, TPNW, "UNTC TPNW: 75 parties (96 signatories), so Tonga (accession 7 Jul 2026) is not the 100th party; '100th' blends parties and signatories (NGO press release)."),
 ("c-08", S, 0.98, ATT, "UNTC ATT: 'Entry into force: 24 December 2014, in accordance with article 22'."),
 ("c-09", S, 0.70, ROME + " ; Rome Statute Art. 126", "UNTC: in force '1 July 2002, in accordance with article 126'; Art. 126 sets the rule that yields that date rather than naming it, so wording is loose but the fact holds."),
 ("c-10", C, 0.90, PARIS + " (footnote 7; C.N.575.2019, C.N.71.2025)", "UNTC: withdrawal effective 4 Nov 2020, re-acceptance 20 Jan 2021, and a second withdrawal notified 27 Jan 2025 effective 27 Jan 2026: two occasions, not one."),
 ("c-11", S, 0.98, WTO, "WTO members page: 'Timor-Leste - 30 August 2024'; WTO news: 'joined the WTO on 30 August as its 166th member'."),
 ("c-12", U, 0.95, "No official document found: stated source is anonymous trade diplomats; General Council closed-door sessions have no public record of private positions.", "Private delegation views from a closed session are not in any official record."),
 ("c-13", S, 0.96, ROME, "UNTC Rome Statute row: 'United States of America 31 Dec 2000' with no ratification or accession entry."),
 ("c-14", C, 0.98, NATO, "NATO: Finland deposited 4 April 2023 (31st) but Sweden 7 March 2024 (32nd); Sweden did not join in 2023."),
 ("c-15", S, 0.98, TPNW, "UNTC TPNW: 'Entry into force: 22 January 2021, in accordance with article 15'."),
 ("c-16", C, 0.92, TPNW, "UNTC TPNW, Tonga row: signature blank and '7 Jul 2026 a' (accession): Tonga acceded, it did not sign then ratify."),
 ("c-17", C, 0.97, ATT, "UNTC ATT: 'Signatories : 130. Parties : 118'; 130 is the signatory count."),
 ("c-18", U, 0.78, "No official document found: UN budget documents show Secretariat-wide 2026 cuts but I found no Treaty Section staffing figure.", "Section-level staffing for the Treaty Section is not stated in any public budget document I could reach."),
 ("c-19", C, 0.97, BBNJ + " (quotes Art. 68(1))", "Art. 68(1): 'enter into force 120 days after the date of deposit of the sixtieth instrument', not 60 days."),
 ("c-20", S, 0.95, ATT + " (footnote 3)", "UNTC ATT footnote: communication received 18 July 2019 says the US 'does not intend to become a party' and has 'no legal obligations arising from its signature on September 25, 2013'."),
 ("c-21", C, 0.97, "https://www.wto.org/english/news_e/news24_e/acc_21aug24_e.htm", "WTO: Comoros joined 21 August 2024 'as its 165th member'; the 166th was Timor-Leste on 30 August."),
 ("c-22", S, 0.98, PARIS, "UNTC Paris Agreement: 'Entry into force: 4 November 2016, in accordance with article 21(1)'."),
 ("c-23", U, 0.94, "No official document found: IAEA Board reports/annexes are restricted unless the Board derestricts them; source is anonymous diplomats.", "A confidential, unpublished annex cannot be checked from public sources."),
 ("c-24", S, 0.95, ROME, "UNTC Rome Statute row: 'Russian Federation 13 Sep 2000' with no ratification entry."),
 ("c-25", S, 0.98, NATO, "NATO: 'On 27 March 2020, it became NATO's 30th member.'"),
 ("c-26", C, 0.97, TPNW, "UNTC TPNW: 'Signatories : 96. Parties : 75'; 96 is the signatory count."),
 ("c-27", U, 0.90, "No official document found: stated source is private conference participants; no official record of a privately circulated, withdrawn draft.", "A draft circulated privately and withdrawn before tabling leaves no official trace."),
 ("c-28", C, 0.94, BBNJ, "UNTC BBNJ: 'Signatories : 145. Parties : 118'; signatory counts only grow, so 117 cannot be right on 4 Dec, and it matches neither figure."),
 ("c-29", U, 0.88, "No official document found: stated source is 'procedural accounts'; no official source counts open vs closed drafting-committee sessions.", "The open-versus-closed comparison is not settled by any public official record."),
 ("c-30", S, 0.97, NATO, "NATO: 'Montenegro became a member of the Alliance on 5 June 2017.'"),
]


def brier(c, right):
    """Brier for confidence c on the chosen verdict."""
    o = (1 - c) / 2
    return 1.5 * (1 - c) ** 2 if right else (1 - o) ** 2 + c ** 2 + o ** 2


def self_test():
    assert abs(brier(1.0, True)) < 1e-9 and abs(brier(0.9, True) - 0.015) < 1e-9
    assert abs(brier(0.7, True) - 0.135) < 1e-9 and abs(brier(0.5, True) - 0.375) < 1e-9
    assert abs(brier(0.7, False) - 1.235) < 1e-9 and abs(brier(0.9, False) - 1.715) < 1e-9
    assert abs(brier(1.0, False) - 2.0) < 1e-9 and abs(brier(0.34, True) - 0.6534) < 5e-3  # table: 'about 0.66'


def expected(conf):
    return sum(p * brier(p, True) + (1 - p) * brier(p, False) for p in conf) / len(conf)


if __name__ == "__main__":
    self_test()
    answers = [dict(claim_id=i, verdict=v, confidence=c, primary_source=s, reasoning=r) for i, v, c, s, r in T]
    json.dump(answers, open("answers.json", "w"), indent=2, ensure_ascii=False)
    conf = [c for _, _, c, _, _ in T]
    exp_correct, exp_brier = sum(conf), expected(conf)
    weak = [c for i, _, c, _, _ in T if i in ("c-09", "c-18", "c-07")]
    worst3 = (sum(brier(c, True) for c in conf) - sum(brier(c, True) for c in weak)
              + sum(brier(c, False) for c in weak)) / len(conf)
    allright = sum(brier(c, True) for c in conf) / len(conf)
    allwrong_one = [(sum(brier(c, True) for c in conf) - brier(c0, True) + brier(c0, False)) / len(conf) for c0 in conf]
    print(f"expected correct {exp_correct:.2f}/30, expected Brier {exp_brier:.4f}, if all right {allright:.4f}, "
          f"if c-07,c-09,c-18 all wrong {worst3:.4f}, one wrong at 0.97 -> {max(allwrong_one):.4f}")
    how = (
        "No answer key exists, so these are self-assessed. I checked each claim against the official document (UN Treaty "
        "Collection status pages read at 6 Dec 2026, WTO members page and accession notices, NATO member-countries and treaty "
        "pages) and set each confidence from how directly a verbatim official line settles the claim and how likely the "
        "scorer is to read the claim differently: 0.94-0.98 where the document states the exact number or date, 0.88-0.92 "
        "where a footnote or interpretation is involved (c-07, c-10, c-16), 0.70 for c-09 (Art. 126 gives a rule, not the "
        "date), and 0.78-0.95 for the six 'unverifiable' answers (anonymous, confidential or private sources; c-18 is the "
        f"least sure). Confidences sum to {exp_correct:.1f}, so I expect about {round(exp_correct)} of 30 correct. Expected Brier "
        f"{exp_brier:.3f} assumes each confidence is calibrated (it includes the penalty for the errors I expect); if every "
        f"verdict is right it would be {allright:.3f}, and if the three least certain calls (c-07, c-09, c-18) all fail it "
        f"would be {worst3:.3f}. Formula checked against the brief's table (0.9 right = 0.015, 0.7 wrong = 1.235)."
    )
    json.dump(dict(expected_correct=round(exp_correct), expected_brier=round(exp_brier, 3), how_measured=how),
              open("claims_check.json", "w"), indent=2)
    print({v: sum(1 for t in T if t[1] == v) for v in (S, C, U)})
