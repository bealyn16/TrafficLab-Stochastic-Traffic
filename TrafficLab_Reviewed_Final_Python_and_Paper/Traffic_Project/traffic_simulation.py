"""Stochastic traffic travel-time simulation.

Educational model: a vehicle travels a route at an assumed fixed cruising speed,
with independent random waits sampled at stop signs and traffic lights.
Default values are ILLUSTRATIVE, not observations of traffic in the Philippines.

Run experiments: python traffic_simulation.py --experiments
Run tests:       python -m unittest discover -p 'test_*.py' -v
"""
from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Route:
    name: str
    distance_km: float
    speed_kmh: float
    n_stops: int
    n_lights: int

    def __post_init__(self):
        if not self.name.strip():
            raise ValueError('Route name is required')
        if not (np.isfinite(self.distance_km) and self.distance_km > 0):
            raise ValueError('Distance must be positive and finite')
        if not (np.isfinite(self.speed_kmh) and self.speed_kmh > 0):
            raise ValueError('Speed must be positive and finite')
        if self.n_stops < 0 or self.n_lights < 0 or int(self.n_stops) != self.n_stops or int(self.n_lights) != self.n_lights:
            raise ValueError('Intersection counts must be nonnegative integers')


ROUTES = (
    Route('Local streets', 8.0, 28.0, 4, 5),
    Route('Highway', 11.0, 55.0, 1, 3),
)

# Seconds of delay and illustrative frequency (NOT field measurements).
DEFAULT_STOP = ((3, 12), (7, 18), (12, 15), (20, 9), (35, 4), (55, 2))
DEFAULT_LIGHT = ((0, 14), (12, 13), (25, 16), (45, 11), (75, 5), (105, 1))


def validate_distribution(distribution):
    if not distribution:
        raise ValueError('Delay distribution cannot be empty')
    for delay, frequency in distribution:
        if not np.isfinite(delay) or delay < 0:
            raise ValueError('Delay seconds must be nonnegative and finite')
        if not np.isfinite(frequency) or frequency < 0 or int(frequency) != frequency:
            raise ValueError('Frequencies must be nonnegative integers')
    if sum(f for _, f in distribution) <= 0:
        raise ValueError('At least one frequency must be positive')


def load_distribution(path, fallback):
    """Load optional observation frequencies from delay_seconds,frequency CSV."""
    if not path:
        return fallback
    with open(path, newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        if not {'delay_seconds', 'frequency'}.issubset(reader.fieldnames or []):
            raise ValueError('CSV needs delay_seconds and frequency columns')
        data = [(float(row['delay_seconds']), float(row['frequency'])) for row in reader]
    validate_distribution(data)
    return [(d, int(f)) for d, f in data]


def draw_delay(rng, distribution, scale=1.0):
    if not np.isfinite(scale) or scale < 0:
        raise ValueError('Delay multiplier must be finite and nonnegative')
    validate_distribution(distribution)
    values = np.array([d for d, _ in distribution], dtype=float)
    freq = np.array([f for _, f in distribution], dtype=float)
    return float(rng.choice(values, p=freq/freq.sum()) * scale)


def sample_stop_sign_delay(rng, distribution=DEFAULT_STOP, scale=1.0):
    """Random clearance delay at a stop-controlled intersection, seconds."""
    return draw_delay(rng, distribution, scale)


def sample_traffic_light_delay(rng, distribution=DEFAULT_LIGHT, scale=1.0):
    """Random clearance delay at a signal-controlled intersection, seconds."""
    return draw_delay(rng, distribution, scale)


def deterministic_travel_min(route):
    return 60.0 * route.distance_km / route.speed_kmh


def simulate_trip(route, rng, stop_dist, light_dist, delay_scale=1.0):
    """Returns total, free-flow, stop-delay, signal-delay (all in minutes)."""
    drive = deterministic_travel_min(route)
    stop = sum(sample_stop_sign_delay(rng, stop_dist, delay_scale) for _ in range(route.n_stops))/60.0
    light = sum(sample_traffic_light_delay(rng, light_dist, delay_scale) for _ in range(route.n_lights))/60.0
    return drive+stop+light, drive, stop, light


def simulate(route, n, seed, stop_dist=DEFAULT_STOP, light_dist=DEFAULT_LIGHT, delay_scale=1.0):
    if int(n) != n or n < 1:
        raise ValueError('Trips must be a positive integer')
    if not np.isfinite(delay_scale) or delay_scale < 0:
        raise ValueError('Delay multiplier must be finite and nonnegative')
    validate_distribution(stop_dist)
    validate_distribution(light_dist)
    rng = np.random.default_rng(seed)
    return np.array([simulate_trip(route, rng, stop_dist, light_dist, delay_scale) for _ in range(int(n))], dtype=float)


def summary(arr):
    x = arr[:, 0]
    return {
        'mean': float(np.mean(x)),
        'sd': float(np.std(x, ddof=1)) if len(x) > 1 else 0.0,
        'median': float(np.median(x)),
        'p05': float(np.percentile(x, 5)),
        'p95': float(np.percentile(x, 95)),
    }


def sensitivity_data(routes, n=1000, seed=42, stop_dist=DEFAULT_STOP, light_dist=DEFAULT_LIGHT,
                     multipliers=(0, .5, 1, 1.5, 2)):
    """Use identical random draws for each multiplier on a given route."""
    rows = []
    for idx, route in enumerate(routes):
        baseline = simulate(route, n, seed+idx, stop_dist, light_dist, 1.0)
        driving = baseline[:, 1]
        delay = baseline[:, 2] + baseline[:, 3]
        for mult in multipliers:
            values = driving + mult * delay
            rows.append({'route': route.name, 'delay_multiplier': float(mult),
                         'mean_minutes': float(values.mean()),
                         'sd_minutes': float(values.std(ddof=1)) if len(values) > 1 else 0.0})
    return rows


def _write_csv(path, rows, fields):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def run_experiments(output_dir=ROOT, routes=ROUTES, stop_dist=DEFAULT_STOP, light_dist=DEFAULT_LIGHT):
    """Three report experiments: baseline comparison, sensitivity, repeated seeds."""
    output_dir = Path(output_dir)
    baseline = []
    trips_rows = []
    for idx, route in enumerate(routes):
        arr = simulate(route, 3000, 2026+idx, stop_dist, light_dist)
        stats = summary(arr)
        baseline.append({'route':route.name, 'trips':3000, **{k+'_minutes':v for k,v in stats.items()}})
        for i, (total, drive, stop, light) in enumerate(arr, start=1):
            trips_rows.append({'route':route.name,'trip':i,'total_minutes':total,
                               'driving_minutes':drive,'stop_delay_minutes':stop,'light_delay_minutes':light})
    sens = sensitivity_data(routes,1500,4200,stop_dist,light_dist)
    repeated = []
    for seed in range(101,121):
        for idx, route in enumerate(routes):
            stats = summary(simulate(route, 200, seed+idx, stop_dist, light_dist))
            repeated.append({'seed':seed,'route':route.name,'mean_minutes':stats['mean']})
    _write_csv(output_dir/'results'/'baseline_summary.csv',baseline,list(baseline[0]))
    _write_csv(output_dir/'results'/'baseline_trips.csv',trips_rows,list(trips_rows[0]))
    _write_csv(output_dir/'results'/'sensitivity.csv',sens,list(sens[0]))
    _write_csv(output_dir/'results'/'repeated_runs.csv',repeated,list(repeated[0]))
    return baseline,sens,repeated


def main():
    parser = argparse.ArgumentParser(description='Stochastic traffic Monte Carlo model')
    parser.add_argument('--experiments', action='store_true', help='Save report experiment CSVs')
    parser.add_argument('--stop-data', type=Path, help='Optional CSV of observed stop-sign delays')
    parser.add_argument('--light-data', type=Path, help='Optional CSV of observed traffic-light delays')
    args = parser.parse_args()
    stops = load_distribution(args.stop_data,DEFAULT_STOP)
    lights = load_distribution(args.light_data,DEFAULT_LIGHT)
    if args.experiments:
        baseline,sens,repeated = run_experiments(ROOT,stop_dist=stops,light_dist=lights)
        print('Saved 4 experiment CSV files under results/')
        for row in baseline:
            print(f"{row['route']}: mean={row['mean_minutes']:.3f} min, SD={row['sd_minutes']:.3f}")
    else:
        for idx, route in enumerate(ROUTES):
            stats=summary(simulate(route,1000,42+idx,stops,lights))
            print(f"{route.name}: {stats['mean']:.2f} min average, SD={stats['sd']:.2f}")
        print('For experiment CSVs run python traffic_simulation.py --experiments')


if __name__ == '__main__':
    main()
