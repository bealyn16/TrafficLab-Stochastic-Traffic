# TrafficLab - Reviewed Computational Science Final Project

Topic: **Stochastic Model of Traffic** (Gordon & Guilfoos, Chapter 14, Sec. 14.3.7).

## Files required to run
- `app.py`: Streamlit user interface, results, charts, and input controls
- `traffic_simulation.py`: stochastic traffic numerical model and experiment export
- `arcade_scene.py`: pixel car animation + ORIGINAL background music and click sounds (requested by the group)
- `test_traffic_simulation.py`: 12 automated verification tests
- `requirements.txt`: Python dependencies

**Keep all three main `.py` files in the same directory.**

## Set up on Windows PowerShell
From the extracted `Traffic_Project` directory:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

After launching, open the local URL printed in the terminal. To run experiments or tests in a *second* terminal:

```powershell
.\.venv\Scripts\python.exe traffic_simulation.py --experiments
.\.venv\Scripts\python.exe -m unittest discover -p "test_*.py" -v
```

If your system does not have Python 3.11, use a compatible Python 3 installation and corresponding virtual environment.

## What was retained or removed
- **Retained:** local-streets vs highway comparison, independent random stop-sign and traffic-light delays, adjustable route parameters, delay multiplier, random seed, trip distributions, mean/SD/percentiles, sensitivity analysis, exportable results, optional observed-delay upload, verification tests.
- **Retained at the student's request:** colorful pixel-car animation, background music, and click effects. The scene is decorative and does NOT change Monte Carlo outcomes.
- **Removed:** redundant demo instructions, duplicate data tables, and nonessential sidebar checklists from the audited earlier versions.
- **Corrected:** separate sampler functions for stop and light delays and strict rejection of fractional observation-frequency counts.

## Model and data limits
**Important:** The default stop-sign/traffic-light delay frequencies, route distances and speeds are ILLUSTRATIVE. They are not field measurements. Chapter 14 instructs students to sample representative intersections in their community. The model is verified by tests but **not externally validated** without actual observed travel times.

The original Chapter 2 traffic assignment models individual street/highway *segments*. This implementation aggregates route distance and intersection counts rather than representing every named segment. The mathematical sum has the same route-level form under the constant-speed assumption, but it is a simplification. Make sure your instructor accepts this abstraction if exact segment-by-segment modeling is expected.

## Paper
`Stochastic_Traffic_Final_Paper.pdf` is the ACM-class research paper for the 8 required sections. Replace the group name/member placeholder before submission. The `.tex` source is also included so it can be edited and recompiled.

## Outstanding project-wide requirements
1. Actual local intersection observations and independent journey times, if you want real-world validation.
2. Student group names/member contributions and any instructor-required cover information.
3. Recorded demonstration of running the program and interpreting the output (required by the guide).
4. Presentation: 15 minutes + 5 minutes Q&A.
