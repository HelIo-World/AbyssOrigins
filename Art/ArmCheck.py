"""Check the shipped skinned triangles, with no .blend open or scene edits.

blender -b --factory-startup --python-exit-code 3 -P Art/ArmCheck.py -- TAG
    --clips gesture,walk,idle,end --lod 0,1,2 --step 1 --cuts .20,.46,.70

TAG names a Proof subdirectory. Run Inventory.py after changing the master.
L/R follow Rig.py (.L is negative X in the front plate). Positions are local
Unity millimetres, +Y up, -Z forward. Worst means longest total transverse
intersection curve in one sampled pose. This measures neither penetration
depth nor containment. Shared edges, tangencies and coplanar contacts do not
count. Every sampled frame is independent, including both clip endpoints.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys
import time
import numpy as np

ART = Path(__file__).resolve().parent
MODELS = ART.parent / 'Assets/Moss/Models'
MESHES = ('Traveler', 'TravelerWalk', 'TravelerHill')
PREFIX = dict(gesture='gesture-', walk='', idle='idle-', end='end-',raise_paw='raise-',lower='lower-',cue='cue-')
NAMES = ('root', 'upper', 'forearm', 'hand')
EPS = .0005  # mm, several float32 ulps at character scale


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def rounded(v):
    return np.round(np.asarray(v, dtype=float), 3).tolist()


def read_mesh(name):
    raw = (MODELS / (name + '.meshbin')).read_bytes()
    tag, n, nf, stride = struct.unpack_from('<4sIII', raw)
    check(tag == b'MSH1' and stride == 40 and len(raw) == 16+40*n+12*nf, name+' topology')
    v = np.frombuffer(raw, 'V40', n, 16)
    p = v.view('<f4').reshape(n, 10)[:, :3].copy()
    uv_y = v.view('<f2').reshape(n, 20)[:, 15].astype('f')
    faces = np.frombuffer(raw, '<i4', nf*3, 16+40*n).reshape(-1, 3)
    check(np.isfinite(p).all() and faces.min() >= 0 and faces.max() < n, name+' vertex range')
    return p, uv_y, faces, hashlib.sha256(v).digest()


def read_clip(path):
    raw = path.read_bytes()
    n, bones, hz = struct.unpack_from('<IIf', raw)
    check(n and bones and np.isfinite(hz) and hz > 0 and len(raw) == 12+4*n*(12*bones+4), str(path))
    data = np.frombuffer(raw, '<f4', offset=12).reshape(n, -1)
    check(np.isfinite(data).all(), 'Non-finite pose in '+str(path))
    return data[:, :-4].reshape(n, bones, 3, 4), data[:, -4:], hz


def source_ids(master, p):
    # Levels.decimate retains selected knots in source order, but the far
    # level drops some complete pieces. Do not carry high-LOD offsets over.
    src = master.view('V12').ravel()
    dst = p.view('V12').ravel()
    at = np.empty(len(p), 'i')
    i = 0
    for j, pos in enumerate(dst):
        while i < len(src) and src[i] != pos:
            i += 1
        check(i < len(src), 'LOD is not an ordered subset of the master at vertex '+str(j))
        at[j] = i
        i += 1
    return at


def part(name, group, side):
    for prefix, label in (('Soft arm', 'arm'), ('Pearl claw', 'claw'),
                          ('Palm pad', 'pad'), ('Claw shine', 'shine')):
        if name.startswith(prefix):
            return label+side
    if name.startswith(('Sidelock', 'Loose curl', 'Silk filament')):
        return 'lock'+side
    if name.startswith('Neck'):
        return 'neck'
    if name == 'Tail':
        return 'tail'
    return {1:'face-jaw', 2:'ears', 3:'cap', 4:'hair', 5:'torso', 6:'fleece',
            7:'mantle'+side, 8:'sash', 9:'pants'+side, 10:'pendant'+side,
            11:'mouth', 12:'eyes', 13:'bag'+side}[int(group[:2])]


def inventory(master, width):
    p, u, faces, _ = master
    rows = json.loads((ART/'Blocks.json').read_text(encoding='utf8'))
    counts = [row[4] for row in rows]
    check(sum(counts) == len(p), 'Refresh Blocks.json using Inventory.py')
    bounds = np.cumsum([0]+counts)
    owner = np.repeat(np.arange(len(rows), dtype='i'), counts)
    labels, arm_sides = [], []
    rings = np.full(len(p), -1., 'f')
    for j, (idx, name, group, kind, num, lo, hi) in enumerate(rows):
        start, stop = bounds[j:j+2]
        q = p[start:stop]
        source = q*[1000., -1000., -1000.]+[0., 1218., 0.]
        check(idx == j and np.allclose([source.min(0), source.max(0)], [lo, hi], atol=.11),
              'Blocks.json does not match '+name+' #'+str(j))
        side = '.L' if q[:, 0].mean() < 0 else '.R'
        label = part(name, group, side)
        labels.append(label)
        if label.startswith('arm.'):
            arm_sides.append(side)
            t = u[start:stop]
            if width:
                check(num % width == 0 and num > width, 'Invalid --ring-size for '+name)
                t = np.repeat(np.linspace(0., 1., num//width), width)
            check(t[0] == 0 and t[-1] == 1 and np.all(np.diff(t) >= 0) and len(np.unique(t)) >= 5,
                  'Expected ordered ring UV.y for '+name+' or pass --ring-size')
            rings[start:stop] = t
    check(sorted(arm_sides) == ['.L', '.R'], 'Expected one Soft arm on each side')
    check((np.ptp(owner[faces], axis=1) == 0).all(), 'Component boundary bisects master triangles')
    return owner, rings, labels, [r[1] for r in rows]


def signed(tri, other):
    normal = np.cross(other[:, 1]-other[:, 0], other[:, 2]-other[:, 0])
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1.e-18)
    return np.einsum('nki,ni->nk', tri-other[:, :1], normal)


def section(tri, dist):
    # The isolated vertex lies on the opposite side from the other two.
    positive = dist > 0
    i = (positive == (positive.sum(1) == 1)[:, None]).argmax(1)
    row = np.arange(len(i))
    a, d = tri[row, i], dist[row, i]
    def edge(k):
        j = (i+k) % 3
        return a+(tri[row, j]-a)*(d/(d-dist[row, j]))[:, None]
    return edge(1), edge(2)


def crossings(pts, faces, pairs, rings):
    # The two surface cuts must overlap along their common line. Reject
    # tangencies and adjacency, while retaining a fold beyond a shared tip.
    fa, fb = faces[pairs[:, 0]], faces[pairs[:, 1]]
    keep = (fa[:, :, None] == fb[:, None, :]).any(2).sum(1) < 2
    pairs = pairs[keep]
    a, b = pts[fa[keep]].astype('d'), pts[fb[keep]].astype('d')
    da, db = signed(a, b), signed(b, a)
    keep = (da.min(1) < -EPS) & (da.max(1) > EPS) & (db.min(1) < -EPS) & (db.max(1) > EPS)
    pairs = pairs[keep]
    # Interpolate ring coordinates onto the crossing itself. A coarser
    # triangle may span both the hidden shoulder and the exposed arm.
    def cut(t, dist, which):
        r = rings[faces[pairs[:, which]]]
        return section(np.concatenate((t[keep], r[:, :, None]), axis=2), dist[keep])
    a0, a1 = cut(a, da, 0)
    b0, b1 = cut(b, db, 1)
    direction = (a1-a0)[:, :3]
    length = np.linalg.norm(direction, axis=1)
    direction /= np.maximum(length[:, None], 1.e-18)
    u = np.einsum('ni,ni->n', (b0-a0)[:, :3], direction)
    v = np.einsum('ni,ni->n', (b1-a0)[:, :3], direction)
    low, high = np.maximum(0., np.minimum(u, v)), np.minimum(length, np.maximum(u, v))
    valid = high-low > EPS
    centers = a0[:, :3]+direction*((low+high)*.5)[:, None]
    ends = np.column_stack((low, high))[valid]
    ra = a0[valid, 3:4]+ends/length[valid, None]*(a1-a0)[valid, 3:4]
    rb = b0[valid, 3:4]+(ends-u[valid, None])/(v-u)[valid, None]*(b1-b0)[valid, 3:4]
    return pairs[valid], (high-low)[valid], centers[valid], np.stack((ra, rb), 1)


def bucket(a, b):
    x, y = a.split('.')[0], b.split('.')[0]
    if y not in NAMES+('claw', 'pad', 'shine'):
        # Socket rims are coincident edges. Any transverse crossing is a fault.
        return 'external'
    if a[-1] != b[-1]:
        return 'opposite'
    if x != y and {x,y} <= {'hand','claw','pad','shine'}:
        return 'paw_trim'
    return 'self'


class Model:
    def __init__(self, level, master, inventory, cuts):
        name = MESHES[level]
        p, uv, self.faces, sig = master if level == 0 else read_mesh(name)
        self.name = name
        raw = (MODELS/(name+'Binding.bytes')).read_bytes()
        tag, n, self.bones, signature = struct.unpack_from('<4sII32s', raw)
        check(tag == b'BND1' and n == len(p) and sig == signature and len(raw) == 44+n*16,
              name+' binding does not match mesh')
        self.signature = sig.hex()
        skin = np.frombuffer(raw, 'u1', offset=44).reshape(n, 16)
        check((skin[:, 4:8].sum(1) == 255).all() and skin[:, :4].max() < self.bones, name+' skin weights')
        packed, lookup = np.unique(skin[:, :8].copy().view('V8').ravel(), return_inverse=True)
        packed = packed.view('u1').reshape(-1, 8)
        self.ids, self.w = packed[:, :4], packed[:, 4:].astype('f')/255.
        self.lookup = lookup.ravel()
        self.rest = np.column_stack((p, np.ones(n, 'f')))
        targets = skin[:, 8:].copy().view('<f2').astype('f')
        self.delta = targets[:, :3].copy()
        self.delta[targets[:, 3] <= .5] = 0
        self.channel = (targets[:, 3] >= 1.5).astype('i')
        owner, rings, labels, self.names = inventory
        ix = np.arange(n) if level == 0 else source_ids(master[0], p)
        owner, self.rings = owner[ix], rings[ix]
        check((np.ptp(owner[self.faces], axis=1) == 0).all(), name+' LOD mapping straddles pieces')
        self.piece = owner[self.faces[:, 0]]
        ids = np.asarray(labels, dtype='U24')[owner]
        names = ids[self.faces[:, 0]]
        # Every shoulder edge has a matching skin edge of the chest, with
        # identical encoded weights. This proves the weld stays watertight
        # for any bone palette, not just for the poses captured below.
        chest=np.flatnonzero(ids == 'torso')
        self.seams={}
        for side in ('.L','.R'):
            ring=np.flatnonzero((ids=='arm'+side)&(self.rings==0))
            check(len(ring)==36,name+' lost shoulder on '+side)
            match=np.all(p[ring,None,:]==p[chest][None,:,:],axis=2)
            check((match.sum(1)==1).all(),name+' open shoulder on '+side)
            other=chest[match.argmax(1)]
            check(np.array_equal(skin[ring],skin[other]),name+' weight split at '+side)
            def rim(indices):
                edges=np.column_stack((self.faces.ravel(),np.roll(self.faces,1,axis=1).ravel()))
                select=edges[np.isin(edges,indices).all(axis=1)]
                a,b,c=np.sort(select,axis=1),indices,np.roll(indices,1)
                return sum(np.all(a==x,axis=1).sum()==1 for x in np.sort(np.column_stack((b,c)),axis=1))
            check(rim(ring)==rim(other)==36,name+' open edge at '+side)
            self.seams[side]=len(ring)
        self.paws = {}
        for side in ('.L', '.R'):
            arm = np.flatnonzero(ids == 'arm'+side)
            t = self.rings[arm]
            check(len(t) and t.min() == 0 and t.max() == 1, name+' incomplete arm '+side)
            wrist = arm[t == t[np.argmin(abs(t-cuts[2]))]]
            claw = np.flatnonzero(ids == 'claw'+side)
            check(len(claw), name+' missing claw '+side)
            self.paws[side[-1]] = wrist, arm[t == 1], claw, np.flatnonzero(ids == 'pad'+side)
            idx = np.flatnonzero(names == 'arm'+side)
            # Bands are only for broad-phase boxes. Actual hits use the
            # distal end of the interpolated intersection segment.
            far = self.rings[self.faces[idx]].max(1)
            names[idx] = np.array([k+side for k in NAMES])[np.searchsorted(cuts, far)]
        self.cuts = np.asarray(cuts)
        regions = np.array([[x+s for x in NAMES] for s in ('.L', '.R')])
        self.labels, table = np.unique(np.r_[names, regions.ravel()], return_inverse=True)
        self.label = table.ravel()[:len(names)]
        self.region_ids = table.ravel()[len(names):].reshape(2, 4)
        self.right = np.char.endswith(self.labels, '.R').astype('i')
        is_arm = np.isin(names, [x+s for x in NAMES+('claw','pad','shine') for s in ('.L','.R')])
        self.a = np.flatnonzero(is_arm)
        self.b = np.flatnonzero(~is_arm)
        self.arm_v, local = np.unique(self.faces[self.a].ravel(), return_inverse=True)
        self.arm_tri = local.reshape(-1, 3).tolist()
        self.pts = np.empty_like(p)
        # Broad phase for moving clothes. Each cell encloses all three vertices
        # of every assigned triangle, separately for each influencing bone.
        # Positive normalized skin weights keep the blend inside their union's
        # bounding box. Only nearby vertices need exact four-way skinning.
        arm_keys = np.unique(self.label[self.a, None]*n+self.faces[self.a])
        self.band_v = arm_keys % n
        self.bands = np.r_[0, np.flatnonzero(np.diff(arm_keys//n))+1]
        other = self.faces[self.b]
        center = p[other].mean(1)
        code = np.floor(center*32).astype('i') @ np.array([1,512,512**2])
        self.cell = np.unique(code, return_inverse=True)[1].ravel()
        keys = np.unique(self.cell[:, None]*n+other)
        v = keys % n
        row, col = np.nonzero(skin[v, 4:8])
        v = v[row]
        pair = (keys[row]//n)*self.bones+skin[v, col]
        order = pair.argsort()
        first = np.r_[0, np.flatnonzero(np.diff(pair[order]))+1]
        cells = pair[order[first]]
        self.box_bone = cells % self.bones
        self.box_start = np.r_[0, np.flatnonzero(np.diff(cells//self.bones))+1]
        v = v[order]
        low = np.minimum.reduceat(p[v], first, axis=0)
        high = np.maximum.reduceat(p[v], first, axis=0)
        self.center = np.column_stack(((high+low)*.5, np.ones(len(first), 'f')))
        self.radius = (high-low)*.5 + .000005
        self.expand = np.maximum.reduceat(abs(self.delta[v]), first, axis=0)

    def deform(self, pal, expr):
        skin = np.einsum('nkij,nk->nij', pal[self.ids], self.w)
        def place(v):
            q = self.rest[v]
            q[:, :3] += self.delta[v]*expr[self.channel[v], None]
            self.pts[v] = np.einsum('nij,nj->ni', skin[self.lookup[v]], q)*1000.
        place(self.arm_v)
        mat = pal[self.box_bone]
        centers = np.einsum('nij,nj->ni', mat, self.center)
        half = self.radius + self.expand*abs(expr[:2]).max()
        size = np.einsum('nij,nj->ni', abs(mat[:, :, :3]), half)
        lo = np.minimum.reduceat(centers-size, self.box_start, axis=0)*1000.
        hi = np.maximum.reduceat(centers+size, self.box_start, axis=0)*1000.
        band = self.pts[self.band_v]
        included = np.zeros(len(lo), bool)
        for lower, upper in zip(np.minimum.reduceat(band, self.bands, axis=0),
                                np.maximum.reduceat(band, self.bands, axis=0)):
            included |= ((hi[:, 0] >= lower[0]) & (lo[:, 0] <= upper[0]) &
                         (hi[:, 1] >= lower[1]) & (lo[:, 1] <= upper[1]) &
                         (hi[:, 2] >= lower[2]) & (lo[:, 2] <= upper[2]))
        self.selected = self.b[included[self.cell]]
        v, tri = np.unique(self.faces[self.selected].ravel(), return_inverse=True)
        place(v)
        self.near_v, self.near_tri = v, tri.reshape(-1, 3)

    def candidates(self):
        from mathutils.bvhtree import BVHTree
        arm = self.pts[self.arm_v]
        tree = BVHTree.FromPolygons(arm.tolist(), self.arm_tri, all_triangles=True)
        pairs = []
        own = tree.overlap(tree)
        if own:
            i, j = np.asarray(own, dtype=np.int64).T
            n = len(self.a)
            codes = np.unique(np.minimum(i,j)*n+np.maximum(i,j))
            codes = codes[codes//n != codes % n]
            pairs.append(self.a[np.column_stack((codes//n, codes % n))])
        if len(self.selected):
            other = BVHTree.FromPolygons(self.pts[self.near_v].tolist(), self.near_tri.tolist(), all_triangles=True)
            hits = tree.overlap(other)
            if hits:
                i, j = np.asarray(hits).T
                pairs.append(np.column_stack((self.a[i], self.selected[j])))
        if pairs:
            return np.concatenate(pairs)
        return np.empty((0, 2), 'i')

    def trace(self):
        paws = {}
        for side, (wrist, tip, claws, pad) in self.paws.items():
            v = self.pts[claws]
            paw = dict(wrist=rounded(self.pts[wrist].mean(0)), tip=rounded(self.pts[tip].mean(0)),
                       lowClaw=rounded(v[v[:, 1].argmin()]))
            if len(pad):
                paw['pad'] = rounded(self.pts[pad].mean(0))
            paws[side] = paw
        pairs, lengths, centers, spans = crossings(self.pts, self.faces, self.candidates(), self.rings)
        hits = {}
        if len(pairs):
            labels = self.label[pairs]
            arm = spans[:, :, 0] >= 0
            region = np.searchsorted(self.cuts, spans[arm].max(1))
            labels[arm] = self.region_ids[self.right[labels[arm]], region]
            keys = labels @ np.array([len(self.labels), 1])
            for key in np.unique(keys):
                take = np.flatnonzero(keys == key)
                sample = take[lengths[take].argmax()]
                a, b = self.labels[labels[sample]]
                label = '/'.join((bucket(a,b), a, b))
                ids = self.piece[pairs[sample]]
                ranges = [rounded([r.min(), r.max()]) if r.min() >= 0 else None
                          for r in spans[take].transpose(1, 0, 2)]
                hits[label] = dict(mm=round(float(lengths[take].sum()), 4), pairs=len(take),
                    at=rounded(centers[sample]), triangles=pairs[sample].tolist(),
                    parts=[str(k)+' '+self.names[k] for k in ids],
                    rings=ranges)
        return paws, hits


def sweep(model, proof, clip, args):
    pal, expressions, hz = read_clip(proof/(PREFIX[clip]+'poses.bin'))
    check(pal.shape[1] == model.bones, 'Pose / binding bone count differs for '+clip)
    frames = list(range(0, len(pal), args.step))
    if frames[-1] != len(pal)-1:
        frames.append(len(pal)-1)
    run = model.name+' '+clip
    start = time.perf_counter()
    summary, rows, low = {}, [], {}
    for index, frame in enumerate(frames):
        model.deform(pal[frame], expressions[frame])
        paws, hits = model.trace()
        stamp = dict(frame=frame, s=round((frame % 90 if clip=='cue' else frame)/hz+(3.4 if clip=="lower" else 0), 6))
        if clip=='cue':
            stamp['entry'] = frame // 90
        for side, paw in paws.items():
            if side not in low or low[side]['lowClaw'][1] > paw['lowClaw'][1]:
                low[side] = dict(**stamp, **paw)
        for key, hit in hits.items():
            event = summary.setdefault(key, dict(count=0, first=frame, worst={'mm':0}))
            event['count'] += 1
            event['last'] = frame
            if hit['mm'] > event['worst']['mm']:
                event['worst'] = dict(**stamp, **hit)
        rows.append(dict(**stamp, **paws, hits={k:h['mm'] for k,h in hits.items()}))
        if index == 7 or (index+1) % 200 == 0:
            elapsed = time.perf_counter()-start
            print('ORIGIN arm', run, index+1, '/', len(frames), '%.1f ms/sample' % (1000.*elapsed/(index+1)), flush=True)
    check_keys = [k for k in summary if k.split('/')[0] not in ('paw_trim',)]
    elapsed = time.perf_counter()-start
    report = dict(mesh=model.name, meshVertexSHA256=model.signature, clip=clip, hz=hz,
                  shoulderEdges=model.seams, sourceFrames=len(pal), step=args.step, cuts=args.cuts, ringSize=args.ring_size,
                  units='Unity local mm, +Y up, -Z front, L negative X. mm is intersection curve length.',
                  samples=len(frames), seconds=round(elapsed, 3), lowest=low,
                  review=check_keys, summary=summary, frames=rows)
    path = proof/('arm-'+model.name+'-'+clip+'.json')
    path.write_text(json.dumps(report, ensure_ascii=False, allow_nan=False, separators=(',',':')), encoding='utf8')
    print('ORIGIN arm',run, len(frames),'samples %.2fs' % elapsed, 'review',len(check_keys),
          'mount/trim',len(summary)-len(check_keys),'lowest',[(s,v['s'],v['lowClaw']) for s,v in low.items()],flush=True)
    for key in sorted(check_keys, key=lambda k: -summary[k]['worst']['mm']):
        e = summary[key]
        w = e['worst']
        display = [p.replace('\u2022', '-').encode('ascii', 'replace').decode() for p in w['parts']]
        print('  ',key, e['count'],'samples, worst',w['s'],'s frame',w['frame'],w['mm'],'mm',
              w['at'],display,'rings',w['rings'], flush=True)
    return len(check_keys)


def main(argv):
    import bpy
    check(bpy.app.background, 'Run Blender in background mode')
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('proof')
    ap.add_argument('--clips', default='gesture,walk,idle,end')
    ap.add_argument('--lod', default='0,1,2')
    ap.add_argument('--step', type=int, default=1)
    ap.add_argument('--cuts', default='.20,.46,.70', help='shoulder,elbow,wrist in ring space')
    ap.add_argument('--ring-size', type=int, default=0, help='master vertices per ring, 0 uses UV.y')
    ap.add_argument('--strict', action='store_true', help='fail after reporting if a review group intersects')
    args = ap.parse_args(argv)
    levels = [int(x) for x in args.lod.split(',')]
    clips = args.clips.split(',')
    args.cuts = [float(x) for x in args.cuts.split(',')]
    check(len(args.cuts) == 3 and 0 <= args.cuts[0] < args.cuts[1] < args.cuts[2] < 1, 'Expected --cuts shoulder,elbow,wrist')
    check(args.step > 0 and args.ring_size >= 0 and set(levels) <= {0,1,2} and set(clips) <= PREFIX.keys(), 'Invalid sweep arguments')
    proof = ART.parent/'Proof'/args.proof
    check(proof.is_dir(), str(proof))
    master = read_mesh(MESHES[0])
    info = inventory(master, args.ring_size)
    reviews = 0
    for level in levels:
        model = Model(level, master, info, args.cuts)
        for clip in clips:
            reviews += sweep(model, proof, clip, args)
    check(not args.strict or reviews == 0, 'Review '+str(reviews)+' intersecting groups')


if __name__ == '__main__':
    main(sys.argv[sys.argv.index('--')+1:])
