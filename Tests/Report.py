"""Recompute the accepted offscreen measurements without Unity or third-party modules.
Default: archived Windows captures. --current uses the latest CheckPreview -WithTiming
results in Proof/Bench instead (the editor experiments stay fixed).
"""
import argparse
import csv
import json
import math
from pathlib import Path

proof = Path(__file__).resolve().parents[1] / 'Proof'
tests = proof / 'Verdict'


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def check(ok, message):
    if not ok:
        raise ValueError(message)


def percentile(sorted_values, q):
    x = (len(sorted_values) - 1) * q
    a = int(x)
    return sorted_values[a] + (x - a) * (sorted_values[math.ceil(x)] - sorted_values[a])


def playback(folders):
    intervals = []
    runs = {}
    for folder in folders:
        for name in ('Loop.txt', 'Run.txt'):
            check((folder/name).read_text(encoding='utf-8-sig').startswith('COMPLETE'), folder/name)
        frames = rows(folder/'Playback.csv')
        timing = rows(folder/'Routes.csv')
        check([r['route'] for r in timing] == ['M', 'C'], folder/'Routes.csv')
        check({r['route'] for r in frames} == {'M1', 'C1', 'M2', 'C2'}, folder/'Playback.csv')
        check(all(int(b['frame']) == int(a['frame']) + 1 for a,b in zip(frames,frames[1:])), 'frame gaps')
        dt = [float(r['interval_ms']) for r in frames]
        check(all(0 < n < float('inf') for n in dt), 'intervals')
        intervals.extend(dt)
        samples = [r for r in rows(folder/'Memory.csv') if 3000 <= float(r['elapsed_ms']) <= 81000]
        check(samples, 'no in-run memory samples')
        run = {'frames':len(dt), 'elapsed_s':round(sum(dt)*.001,4),
               'gen0_delta':int(frames[-1]['gc0_count'])-int(frames[0]['gc0_count']),
               'block_median_ms':{r['route']:float(r['median_block_mean_ms']) for r in timing},
               'block_max_ms':{r['route']:float(r['slowest_block_mean_ms']) for r in timing}}
        for key in ('working_set', 'private'):
            values = [int(r[key+'_bytes'])/(1024*1024) for r in samples]
            run[key+'_MiB'] = [round(min(values),2), round(max(values),2)]
        runs[folder.relative_to(proof).as_posix()] = run
    intervals.sort()
    return {'runs':runs,'frames':len(intervals),'wall_s':round(sum(intervals)/1000,4),
            'interval_ms':{name: round(percentile(intervals,q),5)
                           for name,q in zip(('median','p95','p99','max'),(.5,.95,.99,1))},
            'above_20ms':sum(n>20 for n in intervals)}


def study():
    levels = rows(tests/'RouteLevels.csv')
    check(len(levels)==12, 'expected 2 paths x 6 resolutions')
    switches = [sum(int(r[k]) for r in levels) for k in ('pixel_switches','scaled_switches')]
    leaf = {}
    for k, total in [('glide',60),('action',18)]:
        pair = []
        for folder in (proof/'Delta01',tests):
            peaks = [float(r['max_8x8_avg']) for r in rows(folder/'FoliageSwitch.csv')
                     if r['view'].startswith(k+'-')]
            check(len(peaks)==total, 'LOD test size')
            pair.append(max(peaks))
        leaf[k] = pair
    cameras = {}
    for k in ('follow','current'):
        for group in ('solid','plant'):
            f = k+'-'+group
            with (tests/(f+'.csv')).open(encoding='utf-8-sig', newline='') as stream:
                cameras[f] = min(float(r[1]) for r in csv.reader(stream))
    deforms = {}
    for name in ('surface','idle-surface','end-surface'):
        data = json.loads((tests/(name+'.json')).read_text(encoding='utf-8-sig'))
        detail = data['report']
        deforms[name] = {'samples':len(data['frames']),
                         'deepest_sole_mm':min(detail['soleL'][0],detail['soleR'][0]),
                         'seam_microns':detail['seamMicrons'][2]}
    budget = {}
    for r in rows(tests/'Budget.csv'):
        # Full quality is repeated after the other variants. Keep its first measurement.
        budget.setdefault(r['view'],{}).setdefault(r['settings'],float(r['median_ms']))
    depth = {k: round(v['no_depth']-v['full'],3) for k,v in budget.items()}
    return {'visible_switches_before_after':switches, 'worst_8x8_8bit_before_after':leaf,
            'camera_clearance_m':cameras,'geometry':deforms,'depth_savings_ms':depth}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--current',action='store_true')
    args = parser.parse_args()
    folders = [proof/'Bench'] if args.current else [proof/'Play04'/name for name in ('Bench','Repeat')]
    print(json.dumps({'player':playback(folders),'archived_editor_study':study()},indent=2,allow_nan=False))

