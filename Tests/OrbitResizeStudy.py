"""Continuous tilt bound for Study's existing six full-body presets.

Run after OrbitResize.py. The proof uses per-clip support radii measured on
the skinned meshes. It needs no rendered frames, Editor or input injection.
"""
import csv
from math import acos, asin, cos, degrees, radians
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
out = root / 'Proof/OrbitResize'
src = root / 'Assets/Moss'


def check_presets():
    text = (src / 'Scenes/Study.unity').read_text(encoding='utf-8-sig')
    seats = text.split('  views:', 1)[1].split('  - title: ')[1:7]
    if len(seats) != 6 or not all(
        'y: 0.606,' in seat and 'halfHeight: 0.6735' in seat
        and 'orthographic: 1' in seat for seat in seats
    ):
        raise ValueError('Review full-body pivot and ortho sizes')
    # Keep this numeric proof tied to the live, held-shot fit. A change
    # to the formula calls for updating the analytic bound as well.
    fit = ''.join((src / 'Exploration.cs').read_text(encoding='utf-8-sig').split())
    if 'Max(views[index].halfHeight+Min(.04f,.003f*Abs(tilt)),.49f/Max(.2f,lens.aspect))' not in fit:
        raise ValueError('Review FitHeldView before using these bounds')


def clearance(h, radius):
    # |y| <= h, and distance to the pivot <= radius. At absolute pitch a,
    # vertical support is at most R*cos(max(acos(h/R)-a,0)). Minimize
    # half-height minus support on each side of the pitch allowance cap.
    theta = acos(min(1., h / radius))
    cap = radians(.04 / .003)
    slope = degrees(.003)  # meters per radian
    end = radians(63)
    candidates = [0., cap, min(end, theta), end]
    interior = theta - asin(slope / radius)
    if 0 <= interior <= cap:
        candidates.append(interior)
    return min((.6735 + min(.04, slope*a) - radius*cos(max(0., theta-a)), degrees(a))
               for a in candidates)


def main():
    check_presets()
    raw = (out / 'mesh.txt').read_bytes()
    text = raw.decode('utf-16' if raw.startswith(b'\xff\xfe') else 'utf-8-sig')
    rows = []
    for line in text.splitlines():
        tag, model, n, numbers = re.fullmatch(
            r'(\w+) (\w+), (\d+) poses, max front/radial/Y/sphere \(m\) \[(.+)\]', line
        ).groups()
        # Projection stats are recorded at five decimal places.
        _, radial, h, radius = [float(x) + .00001 for x in numbers.split()]
        margin, angle = clearance(h, radius)
        rows.append([tag, model, int(n), round(.49-radial, 6), round(margin-.000001, 6), round(angle, 4)])
    if len(rows) != 12 or min(min(r[3:5]) for r in rows) <= 0:
        raise ValueError('Missing clip or unsafe fit')
    with (out / 'study.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['clip','lod','poses','min_side_m','min_vertical_m','bound_pitch_deg'])
        writer.writerows(rows)
    print(f'{sum(r[2] for r in rows)} poses, yaw free, -48 to +63 degrees, '
          f'aspect >= .2, side >= {min(r[3] for r in rows):.5f} m, '
          f'vertical >= {min(r[4] for r in rows):.5f} m.')


if __name__ == '__main__':
    main()
