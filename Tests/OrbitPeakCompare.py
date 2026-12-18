"""Compare two measured 207,360-frame pressure paths. The trace is temporary."""
import csv
from pathlib import Path
import numpy as np

out = Path(__file__).resolve().parents[1] / 'Proof/OrbitPeak'
columns = 'x y z view fov arm step raw soft limit goal lift pitch yaw'.split()


def load(label):
    data = np.fromfile(out / (label + '-path.bin'), '<f4').reshape(-1, len(columns))
    if data.shape[0] != 207360 or not np.isfinite(data).all():
        raise ValueError('Incomplete path')
    return dict(zip(columns, data.T))


def compare(label):
    a, b = load('baseline'), load(label)
    delta = np.sqrt(sum((b[k] - a[k])**2 for k in ('x', 'y', 'z')))
    keys = ['view', 'fov', 'pitch', 'yaw', 'lift']
    change = {key: abs(b[key] - a[key]) for key in keys}
    different = np.logical_or.reduce([delta > 0] + [d > 0 for d in change.values()])
    step = abs(b['step'] - a['step'])
    with (out / (label + '-delta.csv')).open('w', newline='') as f:
        table = csv.writer(f)
        table.writerow(['frame','eye_delta_m','original_step_m','candidate_step_m',
                        'original_arm_m','candidate_arm_m','original_fov','candidate_fov',
                        'view_delta_deg','yaw_delta_deg'])
        for i in np.flatnonzero(different | (step > 0)):
            table.writerow([i, delta[i], a['step'][i], b['step'][i], a['arm'][i], b['arm'][i],
                            a['fov'][i], b['fov'][i], change['view'][i], change['yaw'][i]])
    print(f"{label}: changed poses {different.sum()} of {len(delta)}, changed step sizes "
          f"{(step > 0).sum()}, max pose delta {delta.max():.7f} m, "
          f"max pitch delta {change['view'].max():.5f} deg, max FOV delta {change['fov'].max():.5f} deg")
    if label == 'reserve':
        if not (different.sum() == 1 and different[24375] and step[24376] > .06
                and b['step'].max() < .35 and change['view'].max() == 0):
            raise AssertionError('Review the retimed correction')


def arcs():
    a, b = [np.genfromtxt(out / (label + '-arc.csv'), delimiter=',', names=True)
            for label in ['baseline','reserve']]
    if len(a) != 132 or not np.array_equal(a[['hz','phase']],b[['hz','phase']]):
        raise ValueError('Arc sweeps out of sync')
    with (out / 'arc-summary.csv').open('w', newline='') as f:
        table = csv.writer(f)
        table.writerow(['hz','samples','smaller','equal','larger','original_peak_m','candidate_peak_m',
                        'original_peak_fov_deg','candidate_peak_fov_deg'])
        for hz in np.unique(a['hz']):
            k = a['hz'] == hz
            d = b['peak_m'][k] - a['peak_m'][k]
            table.writerow([int(hz), k.sum(), (d < 0).sum(), (d == 0).sum(), (d > 0).sum(),
                            a['peak_m'][k].max(), b['peak_m'][k].max(),
                            a['fov'][k].max(), b['fov'][k].max()])
    diff = b['peak_m'] - a['peak_m']
    print(f'Arc peak steps reduced {(diff < 0).sum()}, tied {(diff == 0).sum()}, larger {(diff > 0).sum()}')
    if any((b[key] > a[key] + 1e-5).any() for key in ('peak_m','tilt','d2_m','fov')):
        raise AssertionError('Review arc peaks')


if __name__ == '__main__':
    compare('reserve')
    if (out / 'brake-path.bin').is_file():
        compare('brake')
    arcs()
