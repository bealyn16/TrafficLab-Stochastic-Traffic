# Double-Check Against Uploaded Computational Science Guide & Rubric

Sources: instructor-provided 4-page Final Project Guide and 2-page Final Project Rubric. This assessment is limited to files in this package and the textbook's published traffic capstone description, not unseen teacher-specific instructions.

## Rubric: correctness (40%)
- **Implemented:** deterministic route travel time, random intersection clearance at stop signs and lights, Monte Carlo repeated trips, measured variation, zero-delay baseline, sensitivity to multiplier.
- **Verified:** 12 automated checks pass; numerical experiments run and match the published tables in the PDF.
- **Important limitation:** inputs are synthetic; outcomes should not be claimed to measure Philippine roads. The route-level simplification aggregates Chapter 2's individual segments. Fidelity to *exact* original segment details remains conditional on instructor acceptance.

## Rubric: completeness (40%)
- **Paper:** eight numbered requested sections, ACM `acmart` class, conceptual graphic, equations and variable definitions, simulation procedures, computed results tables, actual result graphs, sensitivity, limitations, complete reference list.
- **Program:** `app.py`, `traffic_simulation.py`, `arcade_scene.py`, tests, and requirements.
- **Still student responsibility:** replace group-name placeholder; gather observations for field validation; record actual program video; provide group contributions if requested.

## Rubric: Python program (20%)
- Running the numerical model: `python traffic_simulation.py --experiments`.
- Running UI: `python -m streamlit run app.py`.
- Tests: `python -m unittest discover -p 'test_*.py' -v`.
- 12/12 tests pass in the preparation environment. The web UI has been syntax-checked but not browser-interaction-tested on the user's Windows machine.

## Features kept and rationale
- Number of trips: Monte Carlo sample size.
- Seed: reproducibility and variation between runs.
- Delay multiplier: sensitivity analysis.
- Route distance/speed/intersections: conceptual inputs and conditions.
- Charts and CSV downloads: required graphics/tables and report evidence.
- Optional observed delay CSV: assists required *where possible* validation and textbook observation instructions.
- Animated cars, game styling, original music and sound effects: retained at the student's express request; purely decorative.

## Clean-up and corrections
- Eliminated explanatory clutter and duplicate tables from the audited UI.
- Dedicated functions for stop-sign and signal delay sampling (mirroring textbook's two stochastic functions).
- CSV frequency loading rejects invalid fractional counts instead of truncating them silently.
- Paper rewritten from the **actual regenerated outputs** and uses ACM LaTeX class; no unsupported field validation claims.
