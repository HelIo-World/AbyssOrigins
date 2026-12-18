"""Read a file-backed motion take in a disposable Blender background scene.

blender -b --factory-startup --disable-autoexec --python-exit-code 3 \
    -P Art/RambleRead.py -- path/to/take.fbx RambleSource --list
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import bpy
import numpy as np

ROOT=Path(__file__).resolve().parents[1]


def load(path):
    ext=path.suffix.casefold()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if ext in ('.glb','.gltf'):
        bpy.context.scene.render.fps=60  # Evaluate glTF time in seconds at the game rate.
    if ext=='.bvh':
        bpy.ops.import_anim.bvh(filepath=str(path),axis_forward='-Z',axis_up='Y',frame_start=1,
                                update_scene_fps=True,update_scene_duration=True)
    elif ext=='.fbx':
        bpy.ops.import_scene.fbx(filepath=str(path),use_anim=True,automatic_bone_orientation=False,
                                  use_image_search=False,ignore_leaf_bones=False)
    elif ext in ('.glb','.gltf'):
        bpy.ops.import_scene.gltf(filepath=str(path),import_pack_images=False)
    elif ext=='.blend':
        bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    else:raise ValueError('Supply BVH, FBX, GLB, glTF or a trusted Blend')
    candidates=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
    if len(candidates)!=1:raise ValueError('Expected one skeleton, got '+str([o.name for o in candidates]))
    return candidates[0]


def main():
    if not bpy.app.background:raise RuntimeError('Background mode required')
    cli=argparse.ArgumentParser()
    cli.add_argument('source',type=Path)
    cli.add_argument('tag')
    cli.add_argument('--action')
    cli.add_argument('--fps',type=float,help='Override only for a known incorrect file timebase')
    cli.add_argument('--list',action='store_true')
    args=cli.parse_args(sys.argv[sys.argv.index('--')+1:])
    path=args.source.resolve(strict=True)
    path.relative_to(ROOT)
    folder=(ROOT/'Proof'/args.tag).resolve()
    if folder.parent!=ROOT/'Proof' or not folder.name.startswith('Ramble'):
        raise ValueError('Expected a Ramble proof folder')
    arm=load(path)
    scene=bpy.context.scene
    label=[b.name for b in arm.data.bones]
    bones=[arm.data.bones[n] for n in label]
    parent=[label.index(b.parent.name) if b.parent else -1 for b in bones]
    actions=list(bpy.data.actions)
    inventory=[dict(name=a.name,start=a.frame_range[0],end=a.frame_range[1],
                    slots=[s.identifier for s in a.slots]) for a in actions]
    fps=float(args.fps or (scene.render.fps/scene.render.fps_base))
    metadata=dict(source=path.relative_to(ROOT).as_posix(),file_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                  blender=bpy.app.version_string,armature=arm.name,bones=label,parents=parent,
                  fps=fps,actions=inventory)
    print('Skeleton',arm.name,len(label),'bones',fps,'Hz',flush=True)
    print(label)
    if args.list:print('Actions',inventory)
    folder.mkdir(exist_ok=True)
    (folder/'skeleton.json').write_text(json.dumps(metadata,indent=2,ensure_ascii=False),encoding='utf8')
    if args.list:return
    if args.action:
        picked=[a for a in actions if a.name.casefold()==args.action.casefold()]
        if not picked:picked=[a for a in actions if args.action.casefold() in a.name.casefold()]
    else:picked=actions
    if len(picked)!=1:raise ValueError('Select exactly one take with --action')
    action=picked[0]
    ad=arm.animation_data_create()
    ad.use_nla=False
    ad.action=action
    if len(action.slots)>1:
        found=[s for s in action.slots if s.identifier[2:] in (arm.name,arm.data.name)]
        if len(found)!=1:raise ValueError('Ambiguous object slots')
        ad.action_slot=found[0]
    elif len(action.slots)==1:ad.action_slot=action.slots[0]
    start,end=map(float,action.frame_range)
    n=round(end-start)+1
    if not (3<=n<=50000 and 0<fps<=500):raise ValueError('Invalid take length or FPS')
    frames=np.linspace(start,end,n)
    scene.frame_set(int(np.floor(start)),subframe=float(start%1))
    bpy.context.view_layer.update()
    base=arm.matrix_world.copy()
    rest=np.array([tuple(base@b.head_local) for b in bones])
    tips=np.array([tuple(base@b.tail_local) for b in bones])
    world=np.empty((n,len(label),3),dtype='f')
    ends=np.empty_like(world)
    dg=bpy.context.evaluated_depsgraph_get()
    for i,t in enumerate(frames):
        scene.frame_set(int(np.floor(t)),subframe=float(t%1))
        obj=arm.evaluated_get(dg)
        root=obj.matrix_world
        for j,name in enumerate(label):
            bone=obj.pose.bones[name]
            world[i,j]=root@bone.head
            ends[i,j]=root@bone.tail
    if not np.isfinite(world).all() or np.ptp(world,axis=0).max()<1.e-6:
        raise ValueError('No moving joints in selected action')
    np.savez_compressed(folder/'take.npz',label=np.asarray(label),parent=parent,rest=rest,tips=tips,
                        poses=world,ends=ends,times=(frames-start)/fps)
    metadata.update(take=action.name,frames=n,seconds=(end-start)/fps,
                    sample_sha256=hashlib.sha256((folder/'take.npz').read_bytes()).hexdigest())
    (folder/'take.json').write_text(json.dumps(metadata,indent=2,ensure_ascii=False),encoding='utf8')
    print('Saved',n,'frames',metadata['seconds'],'seconds to',folder,flush=True)


if __name__=='__main__':main()
