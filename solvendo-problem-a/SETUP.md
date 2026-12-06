# Setup (Problem A)

**Nothing to install.** The matcher uses only the Python 3 standard library (`csv`, `re`, `math`,
`unicodedata`, `collections`). No pip packages, no internet, no compiled extensions.

Requirements
- Linux/macOS with **Python 3** (`python3 --version`). Tested on 3.9.6 and 3.15; the code uses nothing newer than 3.6 syntax.
- `bash`. Nothing else. Uses one CPU core (single-threaded) and about 400 MB of RAM (measured peak 378 MB).

Run

    ./run.sh register_a.csv register_b.csv matches.csv

- Works from any directory; relative or absolute paths are fine.
- If you get "permission denied": `chmod +x run.sh` (or run `bash run.sh ...`).
- Typical runtime on the given 50,000 × 50,000 files: about 8 seconds.
- Output: `matches.csv`, no header, one `a_record_id,b_record_id` per line. One A record can appear
  with several B records (duplicates in B are all reported). The results are deterministic.

Input expectations (same as the given files): UTF-8 CSV with a header row containing
`record_id,name,jurisdiction,city,address_line,incorporated,registry_ref`; any row order; blank
fields allowed. Nothing in the code depends on specific record ids or on the given files.

Optional (not needed to run): `python3 -I experiments/evaluate.py matches.csv sample_key.csv` scores
a result against the sample key; `python3 check_format.py matches.csv` checks the format.
Code layout: `src/` (normalize, blocking, scoring, match, config), `experiments/` (evaluation, tuning,
ablation, perturbation tests, EXPERIMENTS.md).
