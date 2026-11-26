"""TrafficLab — browser-based Monte Carlo travel-time simulation.

Run locally: streamlit run app.py
The illustrative parameters are NOT observed traffic measurements.
"""
from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from arcade_scene import show as show_arcade_scene

from traffic_simulation import (
    DEFAULT_LIGHT,
    DEFAULT_STOP,
    Route,
    deterministic_travel_min,
    simulate,
    summary,
    sensitivity_data,
)

st.set_page_config(
    page_title="TrafficLab | Pixel Traffic Simulator",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Palette -------------------------------------------------------------
BG = "#20183D"
BG_2 = "#31245C"
PANEL = "#2D245A"
PANEL_2 = "#3B306F"
BORDER = "#6E57A3"
TEXT = "#F4F6FF"
MUTED = "#E6DDFB"
YELLOW = "#FFE36E"
ORANGE = "#FF9E54"
RED = "#FF668D"
BLUE = "#74C9FF"
CYAN = "#65F2C7"
GREEN = "#A1F075"
ROAD = "#34435E"
ROAD_EDGE = "#A586D8"
COLORS = {"Local streets": RED, "Highway": CYAN}

st.markdown(
    f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Press+Start+2P&family=Inter:wght@400;500;600;700&display=swap');
:root {{ color-scheme: dark; }}
html, body, [class*="css"], .stApp {{ font-family: 'Inter', sans-serif; color: {TEXT}; }}
body {{ background: {BG}; }}
.stApp {{
    background:
      linear-gradient(rgba(255,255,255,.045) 1px, transparent 1px),
      linear-gradient(90deg, rgba(255,255,255,.045) 1px, transparent 1px),
      radial-gradient(ellipse at 85% 5%, rgba(255,159,119,.28), transparent 30%),
      radial-gradient(ellipse at 8% 30%, rgba(151,105,252,.28), transparent 40%),
      linear-gradient(155deg, #342258 0%, #252051 49%, #164B62 100%);
    background-size: 24px 24px, 24px 24px, auto, auto, auto;
}}
.block-container {{ max-width: 1450px; padding-top: 1rem; padding-bottom: 2rem; }}
section[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, #38215C 0%, #29235A 65%, #204E63 100%);
    border-right: 4px solid {CYAN};
}}
[data-testid="stSidebar"] * {{ color: {TEXT}; }}

h1, h2, h3 {{ color: {TEXT}; font-family: 'Press Start 2P', monospace; line-height: 1.45; }}
h1 {{ font-size: 1.5rem !important; }}
h2 {{ font-size: 1.1rem !important; }}
h3 {{ font-size: 0.9rem !important; }}

.pixel-title {{ font-family: 'Press Start 2P', monospace; letter-spacing: 1px; color: {YELLOW}; font-size: 1.45rem; line-height: 1.5; }}
.pixel-sub {{ color: {MUTED}; font-size: .82rem; text-transform: uppercase; letter-spacing: .18em; margin-top: 6px; }}
.sidebar-title {{ font-family: 'Press Start 2P', monospace; font-size: 1.3rem; color: {YELLOW}; line-height: 1.4; }}
.sidebar-sub {{ color: {MUTED}; font-size: .78rem; text-transform: uppercase; letter-spacing: .18em; margin-top: .35rem; }}
.pixel-label {{ font-family: 'Press Start 2P', monospace; color: {CYAN}; font-size: .7rem; line-height: 1.6; margin: .6rem 0 .2rem; }}

.pixel-panel {{
    background: linear-gradient(145deg, #382D73 0%, #263B6A 100%);
    border: 4px solid {BORDER};
    box-shadow: 0 0 0 4px rgba(0,0,0,.18), inset 0 0 0 2px rgba(255,255,255,.03);
    border-radius: 0;
    padding: 18px 18px 16px 18px;
}}
.hero-panel {{
    position: relative;
    overflow: hidden;
    background:
      radial-gradient(circle at 83% 33%, #FFE18B 0 37px, transparent 39px),
      linear-gradient(180deg, #8B6DE2 0%, #E58AAF 47%, #FFBB87 100%);
    border: 4px solid #E1A5E8;
    box-shadow: 0 0 0 4px rgba(0,0,0,.18);
    padding: 22px 24px 96px 24px;
    margin-bottom: 1rem;
}}
.hero-panel:before {{ content:""; position:absolute; bottom:83px; right:4%; width:120px; height:48px; background: linear-gradient(90deg,#7358B4 0 25%,#9874C9 25% 50%,#7358B4 50% 75%,#9874C9 75%); clip-path:polygon(0 100%,0 35%,15% 35%,15% 10%,33% 10%,33% 55%,53% 55%,53% 0,79% 0,79% 48%,100% 48%,100% 100%); opacity:.8; }}
.hero-copy {{ max-width: 760px; position: relative; z-index: 3; text-shadow: 1px 2px 0 #684c97; }}
.hero-copy p {{ color: #2B224B; text-shadow: none; font-weight: 700; margin-top: .85rem; line-height: 1.7; font-size: .98rem; }}
.hero-road {{
    position: absolute;
    left: 0; right: 0; bottom: 0;
    height: 84px;
    background: repeating-linear-gradient(90deg, #405A67 0 32px, #375260 32px 64px);
    border-top: 9px solid #78D896;
}}
.hero-road:before {{
    content: "";
    position: absolute;
    left: 0; right: 0; top: 38px;
    height: 8px;
    background: repeating-linear-gradient(90deg, {YELLOW} 0 34px, transparent 34px 68px);
    image-rendering: pixelated;
}}
.sky-stars {{ position: absolute; inset: 0; pointer-events: none; opacity: .9; }}
.star {{ position: absolute; width: 8px; height: 8px; background: #FFF4C4; box-shadow: 0 0 0 4px rgba(255,242,182,.14); }}
.car-strip {{ position: absolute; right: 40px; bottom: 18px; display: flex; gap: 22px; z-index: 2; }}
.pixel-car {{ width: 74px; height: 30px; position: relative; image-rendering: pixelated; }}
.pixel-car .body {{ position: absolute; inset: 8px 8px 8px 8px; }}
.pixel-car.red .body {{ background: {RED}; }}
.pixel-car.blue .body {{ background: {CYAN}; }}
.pixel-car .roof {{ position: absolute; left: 22px; right: 22px; top: 3px; height: 10px; background: #F9F1FF; }}
.pixel-car .wheel1, .pixel-car .wheel2 {{ position: absolute; width: 12px; height: 12px; background: #0d1016; bottom: 0; }}
.pixel-car .wheel1 {{ left: 10px; }}
.pixel-car .wheel2 {{ right: 10px; }}

.alert-box {{
    background: #5B3760;
    border: 4px solid #F2B16D;
    padding: 12px 14px;
    color: #FFD8AE;
    margin-bottom: 1rem;
}}
.alert-box strong {{ color: #FFEBC5; }}
.run-bar {{
    background: linear-gradient(90deg, #553975, #29647A);
    border: 4px solid #9573C8;
    padding: 10px 14px;
    font-size: .92rem;
    color: {MUTED};
    margin-bottom: 1rem;
}}
.run-bar strong {{ color: {TEXT}; }}

.stat-card {{
    background: linear-gradient(145deg, #4B397B 0%, #35577A 100%);
    border: 4px solid {BORDER};
    padding: 14px 16px;
    min-height: 132px;
    box-shadow: 0 0 0 4px rgba(0,0,0,.18);
}}
.stat-card:has(.stat-kicker) {{ border-top-color: {CYAN}; }}
.stat-card:has(.stat-kicker) .stat-value {{ color: {YELLOW}; }}
.stat-kicker {{ font-family: 'Press Start 2P', monospace; font-size: .58rem; line-height: 1.65; color: {CYAN}; margin-bottom: 10px; }}
.stat-value {{ font-family: 'Press Start 2P', monospace; font-size: 1.08rem; line-height: 1.6; color: {TEXT}; word-break: break-word; }}
.stat-sub {{ color: {MUTED}; font-size: .9rem; margin-top: 10px; line-height: 1.5; }}

.pixel-pill {{ display: inline-block; border: 3px solid {BORDER}; background: #4C2F77; padding: 5px 8px; font-family: 'Press Start 2P', monospace; font-size: .55rem; color: {YELLOW}; }}

.stTabs [data-baseweb="tab-list"] {{ gap: 10px; border-bottom: 4px solid {BORDER}; }}
.stTabs [data-baseweb="tab"] {{
    background: linear-gradient(90deg, #553975, #29647A);
    border: 4px solid #9573C8;
    border-bottom: none;
    border-radius: 0;
    padding: 10px 14px;
    font-family: 'Press Start 2P', monospace;
    font-size: .58rem;
    color: {MUTED};
}}
.stTabs [aria-selected="true"] {{ color: #24234E; background: {YELLOW}; }}

div.stButton > button[kind="primary"] {{
    background: linear-gradient(90deg, #FF658B 0%, #F89B55 52%, #FFE36E 100%);
    color: #292049;
    border: 4px solid #FFE8A0;
    border-radius: 0;
    min-height: 52px;
    font-family: 'Press Start 2P', monospace;
    font-size: .62rem;
    letter-spacing: .03em;
    box-shadow: 0 0 0 4px rgba(0,0,0,.16);
}}
div.stButton > button:hover {{ border-color: {CYAN}; color: #292049; }}
[data-testid="stExpander"] {{ background: #3D326D; border: 4px solid {BORDER}; border-radius: 0; }}
[data-testid="stExpander"] details summary p {{ font-family: 'Press Start 2P', monospace; font-size: .62rem; color: {TEXT}; line-height: 1.6; }}

[data-testid="stDataFrame"] {{ border: 4px solid {BORDER}; border-radius: 0; overflow: hidden; }}
[data-testid="stDownloadButton"] > button {{ border-radius: 0 !important; border: 4px solid {BORDER} !important; background: #55417E !important; color: {TEXT} !important; }}

.footer-line {{ margin-top: .75rem; color: {MUTED}; font-size: .82rem; text-transform: uppercase; letter-spacing: .12em; }}
.small-note {{ color: {MUTED}; font-size: .86rem; line-height: 1.5; }}

@media (max-width: 980px) {{
    .pixel-title {{ font-size: 1rem; }}
    .hero-panel {{ padding-bottom: 118px; }}
    .car-strip {{ right: 14px; gap: 12px; }}
    .pixel-car {{ width: 58px; height: 24px; }}
    .stat-value {{ font-size: .88rem; }}
}}

/* Candy-color accents for game HUD and form controls */
.stat-card:nth-of-type(1) {{ border-left-color: {RED}; }}
[data-testid="stSlider"] [role="slider"] {{ background: {YELLOW} !important; border-color: {YELLOW} !important; }}
[data-testid="stSlider"] [data-baseweb="slider"] > div {{ color: {YELLOW}; }}
[data-testid="stSidebar"] input {{ background: #261C49 !important; border-color: #8165B3 !important; }}
[data-testid="stSidebar"] [data-testid="stFileUploader"] {{ border-color: {CYAN}; }}
.stTabs [data-baseweb="tab"]:nth-child(1) {{ border-top-color: {RED}; }}
.stTabs [data-baseweb="tab"]:nth-child(2) {{ border-top-color: {YELLOW}; }}
.stTabs [data-baseweb="tab"]:nth-child(3) {{ border-top-color: {GREEN}; }}
.stTabs [data-baseweb="tab"]:nth-child(4) {{ border-top-color: {CYAN}; }}
.stTabs [data-baseweb="tab"]:nth-child(5) {{ border-top-color: #DFA6FF; }}
</style>
""",
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def evaluate(routes_tuple, trips, seed, multiplier, stops_tuple, lights_tuple):
    routes = [Route(*r) for r in routes_tuple]
    stop = list(stops_tuple)
    light = list(lights_tuple)
    sims = {r.name: simulate(r, trips, seed + j, stop, light, multiplier) for j, r in enumerate(routes)}
    return sims


def parsed_uploaded_csv(uploaded, fallback, kind):
    if uploaded is None:
        return fallback, "Illustrative example"
    try:
        df = pd.read_csv(uploaded)
        if not {"delay_seconds", "frequency"}.issubset(df.columns):
            raise ValueError("CSV must contain delay_seconds and frequency columns.")
        if df.empty or df[["delay_seconds", "frequency"]].isna().any().any():
            raise ValueError("CSV contains empty or missing values.")
        if (
            (df["delay_seconds"] < 0).any()
            or (df["frequency"] < 0).any()
            or (df["frequency"] % 1 != 0).any()
            or df["frequency"].sum() <= 0
        ):
            raise ValueError("Delays must be nonnegative; counts must be nonnegative integers with positive sum.")
        data = tuple((float(a), int(b)) for a, b in df[["delay_seconds", "frequency"]].itertuples(index=False, name=None))
        return data, uploaded.name
    except Exception as exc:
        st.sidebar.error(f"{kind}: {exc}. Using illustrative data instead.")
        return fallback, "Illustrative example (CSV rejected)"


def panel_open():
    st.markdown('<div class="pixel-panel">', unsafe_allow_html=True)


def panel_close():
    st.markdown("</div>", unsafe_allow_html=True)


def stat_card(title: str, value: str, sub: str, kicker: str):
    st.markdown(
        f"""
        <div class="stat-card">
            <div class="stat-kicker">{kicker}</div>
            <div class="stat-value">{value}</div>
            <div class="stat-sub"><strong>{title}</strong><br>{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# --- Sidebar -------------------------------------------------------------
with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-title">TRAFFICLAB</div>
        <div class="sidebar-sub">pixel traffic sim studio</div>
        """,
        unsafe_allow_html=True,
    )
    st.divider()
    st.markdown('<div class="pixel-label">simulation settings</div>', unsafe_allow_html=True)
    with st.form("run_settings_form"):

        trips = st.number_input(
            "Trips per route",
            min_value=1,
            max_value=50000,
            value=1000,
            step=500,
            help="Number of Monte Carlo trips simulated for each route.",
        )
        seed = st.number_input(
            "Random seed",
            min_value=0,
            max_value=2_147_483_647,
            value=42,
            step=1,
            help="Use the same seed to reproduce the same results.",
        )
        multiplier = st.slider(
            "Intersection delay multiplier",
            min_value=0.0,
            max_value=3.0,
            value=1.0,
            step=0.1,
            help="1.0 = baseline, 2.0 = doubled delays, 0.0 = no intersection delays.",
        )

        with st.expander("Edit route assumptions", expanded=False):
            st.caption("Change route distances, speeds, and intersection counts.")
            st.markdown("**Local streets**")
            ldist = st.number_input("Distance (km) · Local", 0.1, 300.0, 8.0, 0.5)
            lspeed = st.number_input("Speed (km/h) · Local", 1.0, 140.0, 28.0, 1.0)
            lstops = st.number_input("Stop signs · Local", 0, 50, 4)
            llights = st.number_input("Traffic signals · Local", 0, 50, 5)
            st.markdown("**Highway**")
            hdist = st.number_input("Distance (km) · Highway", 0.1, 300.0, 11.0, 0.5)
            hspeed = st.number_input("Speed (km/h) · Highway", 1.0, 140.0, 55.0, 1.0)
            hstops = st.number_input("Stop signs · Highway", 0, 50, 1)
            hlights = st.number_input("Traffic signals · Highway", 0, 50, 3)

        with st.expander("Load observed delay data", expanded=False):
            st.caption("Optional. Upload CSV files with columns: delay_seconds and frequency.")
            su = st.file_uploader("Stop sign observations", type=["csv"], key="stop_csv")
            lu = st.file_uploader("Traffic signal observations", type=["csv"], key="light_csv")

        run = st.form_submit_button("Run simulation", type="primary", use_container_width=True)

    stops, stop_source = parsed_uploaded_csv(su, tuple(DEFAULT_STOP), "Stop sign CSV")
    lights, light_source = parsed_uploaded_csv(lu, tuple(DEFAULT_LIGHT), "Traffic signal CSV")

# --- Simulation data -----------------------------------------------------
routes = [
    Route("Local streets", ldist, lspeed, int(lstops), int(llights)),
    Route("Highway", hdist, hspeed, int(hstops), int(hlights)),
]
route_tuple = tuple((r.name, r.distance_km, r.speed_kmh, r.n_stops, r.n_lights) for r in routes)

sims = evaluate(route_tuple, int(trips), int(seed), float(multiplier), tuple(stops), tuple(lights))
results = {k: summary(v) for k, v in sims.items()}

records = []
for r in routes:
    s = results[r.name]
    records.append(
        {
            "Route": r.name,
            "Distance (km)": r.distance_km,
            "Speed (km/h)": r.speed_kmh,
            "Stop signs": r.n_stops,
            "Traffic lights": r.n_lights,
            "Free-flow (min)": deterministic_travel_min(r),
            "Mean (min)": s["mean"],
            "Std. dev. (min)": s["sd"],
            "Median (min)": s["median"],
            "5th pct. (min)": s["p05"],
            "95th pct. (min)": s["p95"],
        }
    )

results_df = pd.DataFrame(records).round(3)
trips_df = pd.concat(
    [
        pd.DataFrame(
            {
                "Route": name,
                "Trip": range(1, len(arr) + 1),
                "Total minutes": arr[:, 0],
                "Driving minutes": arr[:, 1],
                "Stop delay minutes": arr[:, 2],
                "Traffic-light delay minutes": arr[:, 3],
            }
        )
        for name, arr in sims.items()
    ],
    ignore_index=True,
).round(3)

winner = min(results, key=lambda k: results[k]["mean"])
diff = abs(results["Local streets"]["mean"] - results["Highway"]["mean"])

# Sensitivity uses identical sampled delays across multipliers to isolate their effect.
scales = (0.0, 0.5, 1.0, 1.5, 2.0)
sens_rows = sensitivity_data(
    routes, n=min(int(trips), 3000), seed=int(seed),
    stop_dist=stops, light_dist=lights, multipliers=scales,
)
sens = pd.DataFrame(sens_rows).rename(columns={
    "delay_multiplier": "Multiplier",
    "route": "Route",
    "mean_minutes": "Mean minutes",
    "sd_minutes": "SD minutes",
}).round(3)

# --- Animated pixel traffic scene + original chiptune audio ------------------
show_arcade_scene()

if su is None and lu is None:
    st.markdown(
        '<div class="alert-box"><strong>Illustrative data.</strong> Default intersection delays and route settings are hypothetical, not field observations. Use observed data for real-world validation.</div>',
        unsafe_allow_html=True,
    )
else:
    st.warning(
        f"Delay data sources — Stop signs: {stop_source}; Traffic signals: {light_source}. Route distance and route speeds still require separate validation."
    )

if run:
    st.toast("Simulation complete. Outputs updated.")

st.markdown(
    f'<div class="run-bar"><strong>Current run</strong> · {trips:,} trips per route · seed {seed} · delay multiplier {multiplier:.1f}×</div>',
    unsafe_allow_html=True,
)

# --- Stat cards ----------------------------------------------------------
r1c1, r1c2 = st.columns(2)
with r1c1:
    stat_card(
        "Local streets",
        f"{results['Local streets']['mean']:.2f} MIN",
        f"Free-flow {results_df.loc[results_df['Route']=='Local streets', 'Free-flow (min)'].iloc[0]:.2f} min · SD {results['Local streets']['sd']:.2f}",
        "ROUTE A",
    )
with r1c2:
    stat_card(
        "Highway",
        f"{results['Highway']['mean']:.2f} MIN",
        f"Free-flow {results_df.loc[results_df['Route']=='Highway', 'Free-flow (min)'].iloc[0]:.2f} min · SD {results['Highway']['sd']:.2f}",
        "ROUTE B",
    )

r2c1, r2c2 = st.columns(2)
with r2c1:
    stat_card("Faster route", winner.upper(), "Route with the lower average travel time.", "WINNER")
with r2c2:
    stat_card("Time gap", f"{diff:.2f} MIN", "Average difference between routes.", "DELTA")

# --- Plotly shared layout ------------------------------------------------
PLOT = dict(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter", color=MUTED, size=13),
    margin=dict(l=10, r=18, t=44, b=26),
    legend=dict(orientation="h", y=-0.22),
)

# --- Tabs ----------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["Overview", "Trip distributions", "Sensitivity lab", "Data and export", "Model notes"]
)

with tab1:
    left, right = st.columns([1.2, 1])
    with left:
        panel_open()
        st.subheader("Route performance")
        fig = go.Figure()
        for row in records:
            fig.add_trace(
                go.Bar(
                    x=[row["Mean (min)"]],
                    y=[row["Route"]],
                    name=row["Route"],
                    orientation="h",
                    marker_color=COLORS[row["Route"]],
                    text=[f"{row['Mean (min)']:.2f} min"],
                    textposition="outside",
                    showlegend=False,
                )
            )
        fig.update_layout(
            **PLOT,
            xaxis_title="Average travel time (minutes)",
            yaxis_title="",
            height=340,
            xaxis=dict(range=[0, max(r["Mean (min)"] for r in records) * 1.25]),
        )
        fig.update_yaxes(showgrid=False)
        st.plotly_chart(fig, use_container_width=True)
        panel_close()

    with right:
        panel_open()
        st.subheader("Reading the result")
        st.markdown(f"**{winner}** is faster by **{diff:.2f} minutes** on average under the current settings.")
        st.markdown(
            "Because this is a stochastic model, the program does not output only one trip time. "
            "It generates a distribution of possible trip times using random intersection delays."
        )
        panel_close()

    panel_open()
    st.subheader("Travel-time summary")
    st.dataframe(results_df, use_container_width=True, hide_index=True)
    panel_close()

with tab2:
    a, b = st.columns([1.3, 0.7])
    with a:
        panel_open()
        st.subheader("Distribution of trip times")
        fig = px.histogram(
            trips_df,
            x="Total minutes",
            color="Route",
            nbins=48,
            opacity=0.7,
            barmode="overlay",
            color_discrete_map=COLORS,
            histnorm="probability density",
        )
        fig.update_layout(**PLOT, xaxis_title="Travel time (minutes)", yaxis_title="Probability density", height=430)
        st.plotly_chart(fig, use_container_width=True)
        panel_close()
    with b:
        panel_open()
        st.subheader("Quick checks")
        st.markdown("**5th to 95th percentile**")
        for route, s in results.items():
            st.write(f"{route}: {s['p05']:.2f} to {s['p95']:.2f} min")
        st.markdown("**Standard deviation**")
        for route, s in results.items():
            st.write(f"{route}: {s['sd']:.2f} min")
        st.markdown(
            '<div class="small-note">These ranges describe individual simulated trips, not confidence intervals for the mean.</div>',
            unsafe_allow_html=True,
        )
        panel_close()

with tab3:
    panel_open()
    st.subheader("Effect of changing the delay multiplier")
    st.markdown("Keep the route definitions fixed and vary only the scale applied to intersection delays.")
    fig = px.line(
        sens,
        x="Multiplier",
        y="Mean minutes",
        color="Route",
        markers=True,
        color_discrete_map=COLORS,
    )
    fig.update_layout(**PLOT, height=410, yaxis_title="Average travel time (minutes)", xaxis_title="Delay multiplier")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(sens.pivot(index="Multiplier", columns="Route", values="Mean minutes"), use_container_width=True)
    st.markdown(
        '<div class="small-note">The same seed is used across multipliers for each route so the effect of the multiplier is easier to isolate.</div>',
        unsafe_allow_html=True,
    )
    panel_close()

with tab4:
    panel_open()
    st.subheader("Export project outputs")
    st.markdown("Download CSV files produced under the current settings.")
    d1, d2, d3 = st.columns(3)
    with d1:
        st.download_button(
            "Download route summary CSV",
            results_df.to_csv(index=False).encode("utf-8"),
            "route_summary.csv",
            "text/csv",
            use_container_width=True,
        )
    with d2:
        st.download_button(
            "Download simulated trips CSV",
            trips_df.to_csv(index=False).encode("utf-8"),
            "simulated_trips.csv",
            "text/csv",
            use_container_width=True,
        )
    with d3:
        st.download_button(
            "Download sensitivity results CSV",
            sens.to_csv(index=False).encode("utf-8"),
            "sensitivity_results.csv",
            "text/csv",
            use_container_width=True,
        )

    st.markdown("**Data preview**")
    st.dataframe(trips_df.head(30), use_container_width=True, hide_index=True)

    panel_close()

with tab5:
    left, right = st.columns([1.08, 0.92])
    with left:
        panel_open()
        st.subheader("Mathematical model")
        st.latex(r"T_r = 60\frac{d_r}{v_r}+\frac{m}{60}\left(\sum_{i=1}^{n_{s,r}}S_i+\sum_{j=1}^{n_{l,r}}L_j\right)")
        st.markdown(
            "**T** = total trip time (min), **d** = route length (km), **v** = route speed (km/h), **m** = delay multiplier, "
            "and **S** and **L** are sampled stop-sign and traffic-signal delays in seconds."
        )
        st.markdown(
            "**Basic model:** travel time = route distance / constant driving speed. "
            "**Added stochastic component:** sampled waiting times at stop signs and traffic lights. "
            "This relaxes the assumption of no intersection delay. The delay multiplier lets us test parameter sensitivity."
        )
        st.markdown(
            "**Assumptions:** fixed driving speed, independent intersection waits, and no interactions between simulated vehicles. "
            "The moving cars in the banner are a visual illustration, not modeled vehicle trajectories."
        )
        panel_close()
    with right:
        panel_open()
        st.subheader("Verification and validation")
        st.markdown("**Verification**")
        st.markdown("- deterministic time is computed correctly")
        st.markdown("- zero-delay cases behave as expected")
        st.markdown("- seeded runs are reproducible")
        st.markdown("- sampled delays remain nonnegative")
        st.markdown("- exports and CSV loading are tested")
        st.markdown("**Validation status**")
        st.markdown(
            "The current default values are illustrative. For stronger validation, collect observed delays at stop signs and traffic lights, document route distance and free-flow speed, and compare observed trip times with the model outputs."
        )
        panel_close()

    st.markdown('<div class="footer-line">TrafficLab · pixel dashboard edition · classroom simulation model</div>', unsafe_allow_html=True)
