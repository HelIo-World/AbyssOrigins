"""Check one Plate.PawReview capture against the shipped geometry, offline.

Run python Tests/CheckPaws.py [folder]. A fresh capture needs Art/ArmCheck.py
for all seven clip names and Art/ContactSweep.py for the four body tracks.
No Unity, Blender, packages, additional processes or write access required.
"""
from pathlib import Path
import argparse
import hashlib
import json
import struct

root = Path(__file__).resolve().parents[1]
models = root / 'Assets/Moss/Models'
tracks = {'walk': ('', 835, 100), 'idle': ('idle-', 301, 15), 'end': ('end-', 301, 15),
          'gesture': ('gesture-', 421, 100), 'raise_paw': ('raise-', 401, 500),
          'lower': ('lower-', 401, 500), 'cue': ('cue-', 1080, 500)}


def check(value, reason):
    if not value:
        raise ValueError(reason)


def report(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def check_body(folder, prefix, n):
    clip = report(folder / (prefix + 'surface.json'))
    pairs = ['seamMicrons', 'pawL_pawR', 'legL_legR', 'footL_footR', 'hairL_hairR', 'dropL_dropR']
    for side in 'LR':
        pairs += [a+side+'_'+b+side for a, b in [('arm', 'hair'), ('arm', 'drop'),
                   ('arm', 'bag'), ('drop', 'bag'), ('hair', 'bag')]]
        pairs += [name+side+'_belt' for name in ('arm', 'drop', 'hair')]
        pairs += ['paw'+side+'_chest', 'reversed'+side]
    check(len(clip['frames']) == n, prefix + 'surface length')
    for i, frame in enumerate(clip['frames']):
        check(frame['frame'] == i, prefix + 'non-contiguous samples')
        for pair in pairs:
            check(frame[pair] == 0, f'{prefix}surface frame {i}: {pair} = {frame[pair]}')


def check_arms(folder, name):
    raw = (models / (name + '.meshbin')).read_bytes()
    _, count, faces, stride = struct.unpack_from('<4sIII', raw)
    check(stride == 40 and len(raw) == 16 + count*stride + faces*12, name+' mesh size')
    sha = hashlib.sha256(raw[16:16 + count*stride]).hexdigest()
    skin = (models / (name + 'Binding.bytes')).read_bytes()
    check(len(skin) == 44 + count*16 and sha == skin[12:44].hex(), name+' binding')
    total = 0
    for track, (_, n, hz) in tracks.items():
        clip = report(folder / f'arm-{name}-{track}.json')
        label = name + ' ' + track
        check((clip['clip'], clip['mesh'], clip['meshVertexSHA256']) == (track, name, sha), label+' source')
        check(clip['shoulderEdges'] == {'.L': 36, '.R': 36}, label+' shoulder boundary')
        check(clip['sourceFrames'] == clip['samples'] == len(clip['frames']) == n
              and clip['step'] == 1 and clip['hz'] == hz, label+' sampling')
        check(not clip['review'], label+' '+str(clip['review']))
        for i, frame in enumerate(clip['frames']):
            check(frame['frame'] == i, label+' skipped frame')
            # Paw pads and claws root inside the soft paw, by design.
            check(all(k.startswith('paw_trim/') for k in frame['hits']), f'{label} hit at {i}')
        if track == 'gesture':
            for side in 'LR':
                heights = [clip['frames'][i][side]['wrist'][1] for i in (0, 210, 420)]
                check(heights[0] == heights[2] and heights[1] > heights[0]+90, label+' wrist '+side)
        total += n
    print(f'{name}: {count} verts, {faces} triangles, {total} sampled poses')
    return total


def main(folder):
    for track, (prefix, n, hz) in tracks.items():
        data = (folder / (prefix+'poses.bin')).read_bytes()
        check(struct.unpack_from('<IIf', data) == (n, 41, hz)
              and len(data) == 12+n*(41*12+4)*4, track+' pose stream')
        if track in ('walk', 'idle', 'end', 'gesture'):
            check_body(folder, prefix, n)
    total = sum(check_arms(folder, name) for name in ('Traveler','TravelerWalk','TravelerHill'))
    print(f'PASS {total} arm samples across three meshes. Body checks on the near mesh only.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', nargs='?', type=Path, default=root/'Proof/PawDawn')
    main(parser.parse_args().folder)

