# Behavioral RT & Cognitive Trial-Level CSV QA Lab Kit (R & Python)

Zero-dependency R and Python 3 quality-assurance scripts for psychology research-methods courses, teaching assistants, and cognitive labs running online behavioral experiments. Every script runs directly on standard trial-level CSV exports with base R or the Python 3 standard library.

## Quick Classroom & Pre-Recruitment Workflow

1. **Generate a live 60-second trial-level CSV in the browser without signup** (maintained by DOPSYCHO):
   - **Stroop Color-Word Interference (12 balanced congruent/incongruent trials, keyboard 1–4 or touch)**:
     https://www.dopsycho.com/demos/stroop-test-online?utm_source=github&utm_medium=lab_kit&utm_campaign=r25_20261230_1751&utm_content=rt_csv_qa_lab_stroop
   - **Visual Reaction Time (5 trials with variable foreperiod, false-start detection, keyboard vs pointer)**:
     https://www.dopsycho.com/demos/reaction-time-test?utm_source=github&utm_medium=lab_kit&utm_campaign=r25_20261230_1751&utm_content=rt_csv_qa_lab_rt
   - **2-Back Working Memory (16 continuous trials with 1-back/3-back lures and SDT export)**:
     https://www.dopsycho.com/demos/n-back-working-memory-test?utm_source=github&utm_medium=lab_kit&utm_campaign=r25_20261230_1751&utm_content=rt_csv_qa_lab_nback

2. **Run the QA and scoring scripts on either the bundled sample CSVs or your downloaded export**:

```bash
# 1. Stroop interference effect, <150 ms fast-trial screening, and input_mode check (Base R or Python 3)
Rscript scripts/stroop_interference_qa.R data/sample-stroop-trials.csv
python3 scripts/stroop_interference_qa.py data/sample-stroop-trials.csv

# 2. Visual reaction-time anticipation check and keyboard vs pointer cross-device offset (Python 3)
python3 scripts/rt_device_stratify_qa.py data/sample-reaction-time-trials.csv

# 3. 2-Back working-memory hit/FA breakdown and Hautus (1995) log-linear d' and c (Python 3)
python3 scripts/nback_sdt_dprime.py data/sample-n-back-trials.csv
```

## Verified CSV Schemas

| Task | Required Columns | Key Pre-Data QA Checks |
|---|---|---|
| Stroop (`stroop-trials.csv`) | `trial_index, word, ink_color, congruent, correct_key, response_key, correct, rt_ms, input_mode` | Exclude `correct == 0`, `< 150 ms` anticipations, and `> 2500 ms` lapses; verify balanced `congruent` counts and `input_mode` consistency. |
| Reaction Time (`reaction-time-trials.csv`) | `attempt_index, trial_index, foreperiod_ms, response_device, rt_ms, outcome, valid_rt` | Separate `keyboard` and `pointer` latency offsets before pooling cross-device pilot data; flag `false_start` rows before recruitment. |
| 2-Back (`n-back-trials.csv`) | `trial_index, letter, is_target, lure_type, response, rt_ms, outcome` | Apply Hautus (1995) log-linear adjustment for `0%` or `100%` hit/FA rates; inspect `1back_lure` vs `3back_lure` false-alarm clustering. |

## Recommended Classroom Lab Exercise (15 Minutes)

1. Have half the class run the online Reaction Time task on a laptop keyboard and half on a mobile touchscreen or trackpad, then export `reaction-time-trials.csv`.
2. Merge or inspect the two files with `scripts/rt_device_stratify_qa.py` to observe the hardware input latency offset (`pointer - keyboard`) before teaching preregistered exclusion rules.
3. Have every student complete one 12-trial Stroop run, export `stroop-trials.csv`, and run `scripts/stroop_interference_qa.R` to compare individual congruent vs incongruent RT distributions and Welch t-test outputs.

## License

MIT License. Maintained by Max Lam (DOPSYCHO).
