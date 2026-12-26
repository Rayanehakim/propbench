"""PropBench: compare measured propeller maps without extrapolating."""
import argparse
import csv
import hashlib
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
NAMES = {'APC': 'apcsf', 'GWS': 'gwssf'}
D = 0.254  # nominal 10-inch diameter, m
RHO = 1.225  # assumed reference density, kg/m³


def verify():
    """Refuse to mix altered input files into the reference analysis."""
    files = set()
    for line in (ROOT / 'SHA256SUMS').read_text().splitlines():
        digest, path = line.split()
        if hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != digest:
            raise ValueError(f'Input changed: {path}')
        files.add(ROOT / path)
    if files != set((ROOT / 'data').glob('*.txt')):
        raise ValueError('Unexpected set of input runs')


def runs(name, static=False):
    for path in sorted((ROOT / 'data').glob(NAMES[name] + '_*.txt')):
        if ('static' in path.name) != static:
            continue
        data = np.loadtxt(path, skiprows=1)
        if not np.isfinite(data).all() or np.any(np.diff(data[:, 0]) <= 0):
            raise ValueError(f'Invalid observations: {path.name}')
        yield path, data.T


def interpolate(x, grid, values):
    if not np.all((x >= grid[0]) & (x <= grid[-1])):
        raise ValueError(f'Outside measured interval [{grid[0]:.4f}, {grid[-1]:.4f}]')
    return np.interp(x, grid, values)


def static_map(name, density=RHO):
    if not np.isfinite(density) or density <= 0:
        raise ValueError('Density must be finite and positive')
    _, (rpm, ct, cp) = next(runs(name, static=True))
    n = rpm / 60
    thrust = density * n**2 * D**4 * ct
    power = density * n**3 * D**5 * cp
    if np.any(np.diff(thrust) <= 0):
        raise ValueError('Ambiguous inverse thrust curve')
    return rpm, thrust, power


def at_thrust(name, target, density=RHO):
    rpm, thrust, power = static_map(name, density)
    return (interpolate(target, thrust, rpm), interpolate(target, thrust, power))


def at_rpm(name, speed, density=RHO):
    rpm, thrust, power = static_map(name, density)
    return interpolate(speed, rpm, thrust), interpolate(speed, rpm, power)


def cross_validate(name):
    """Predict each interior static power value using its two neighbors."""
    _, thrust, power = static_map(name)
    pred = np.array([np.interp(thrust[i], np.delete(thrust, i), np.delete(power, i))
                     for i in range(1, len(thrust)-1)])
    return 100 * (pred / power[1:-1] - 1)


def efficiency(name, j, center=5000, window=25):
    """Use every nearby sweep covering J. Never bridge gaps in coverage."""
    points = []
    for path, (grid, ct, cp, _) in runs(name):
        rpm = int(path.stem.split('_')[-1])
        if abs(rpm-center) <= window and grid[0] <= j <= grid[-1]:
            c = interpolate(j, grid, ct)
            p = interpolate(j, grid, cp)
            if c > 0 and p > 0:
                points.append((rpm, j*c/p))
    if not points:
        raise ValueError('No positive-thrust run covers that advance ratio')
    return points


def bench(path):
    """Read independent static measurements, retaining signed residuals."""
    with open(path, newline='') as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise ValueError('Template is empty. Add physical trial rows first.')
    for row in rows:
        name = row['prop']
        if name not in NAMES:
            raise ValueError('prop must be APC or GWS')
        speed, force, density = (float(row[k]) for k in ('rpm','thrust_N','density_kg_m3'))
        if not np.isfinite(force) or force < 0:
            raise ValueError('Invalid force')
        expected, _ = at_rpm(name, speed, density)
        yield name, speed, expected, force, 100*(force/expected-1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--thrust', type=float, default=4.0, help='static force in N')
    parser.add_argument('--density', type=float, default=RHO)
    parser.add_argument('--bench', type=Path, help='compare a physical test CSV')
    args = parser.parse_args()
    verify()
    if args.bench:
        print('prop,rpm,predicted_N,measured_N,residual_pct')
        for row in bench(args.bench):
            print(*row, sep=',')
        return
    print(f'{args.thrust:g} N static load at {args.density:g} kg/m³')
    for name in NAMES:
        rpm, power = at_thrust(name, args.thrust, args.density)
        print(f'{name}: {rpm:.0f} rpm | {power:.3f} W shaft power')
    print('Separate forward-flow case at J=0.4 near 5000 rpm')
    for name in NAMES:
        for speed, eta in efficiency(name, .4):
            print(f'{name} at {speed} rpm: {eta:.2%}')


if __name__ == '__main__':
    try:
        main()
    except ValueError as exc:
        raise SystemExit(str(exc))
