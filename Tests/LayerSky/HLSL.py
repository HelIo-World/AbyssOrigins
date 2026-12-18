"""Smoke test each geometric weather pass using the Windows D3D compiler.
Use installed URP shader packages. Actual Unity proof is still required
to confirm the camera depth feed and render order.
"""
from pathlib import Path
import ctypes as C
import re, json, sys
ROOT=Path(__file__).resolve().parents[2]
HERE=ROOT/'Assets/Moss/LayerSky'
CC=C.WinDLL('D3DCompiler_47.dll')
compile_blob=CC.D3DCompile
P=C.c_void_p
PP=C.POINTER(P)
SZ=C.c_size_t
D=C.c_uint32
STR=C.c_char_p
compile_blob.argtypes=[STR,SZ,STR,P,P,STR,STR,D,D,PP,PP]
compile_blob.restype=C.c_int
def blobdata(p):
    if p.value is None:return b''
    vtbl=C.cast(p,C.POINTER(PP)).contents
    def fn(n,k):return C.WINFUNCTYPE(k,P)(vtbl[n])(p)
    data=C.string_at(fn(3,P),fn(4,SZ))
    fn(2,D)
    return data

PREFACE=r'''
#define UNITY_VERSION 600070
#define SHADER_API_D3D11 1
#define UNITY_COMPILER_HLSL 1
#define SHADER_API_DESKTOP 1
#define UNITY_ENABLE_CBUFFER 1
#define SHADER_TARGET 45
#define UNITY_NO_CUBEMAP_ARRAY 0
'''
cache=ROOT/'Library/PackageCache'
libs={path.name.split('@')[0]:path for path in cache.glob('com.unity.render-pipelines.*@*') if path.is_dir()}
buffers={}
OPEN=C.WINFUNCTYPE(C.c_int,P,D,STR,P,PP,C.POINTER(D))
CLOSE=C.WINFUNCTYPE(C.c_int,P,P)
loaded={}
@OPEN
def openfile(ctx,itype,inc,parent,target,length):
    filename=inc.decode('utf8')
    try:
        if filename.startswith('Packages/'):
            _,package,relative=filename.split('/',2)
            path=(libs[package]/relative).resolve()
        else:
            folder=shaderFolder if parent not in buffers else buffers[parent][1].parent
            path=(folder/filename).resolve()
        assert ROOT in path.parents and path.suffix in ('.hlsl','.cginc','.h')
        if path not in loaded:
            content=path.read_bytes().lstrip(b'\xef\xbb\xbf')
            # Windows FXC cannot parse zero-argument macros. Preserve their
            # expansion and parse empty calls with a dummy parameter.
            content=re.sub(rb'(#define\s+\w+)\(\)',rb'\1(fxc_unused)',content)
            loaded[path]=content.replace(b'#include_with_pragmas',b'#include')
        content=loaded[path]
        data=C.create_string_buffer(content)
        address=C.addressof(data)
        buffers[address]=(data,path)
        target[0]=address
        length[0]=len(content)
        return 0
    except Exception as exc:
        print('include',filename,'failed',repr(exc));return -1
@CLOSE
def closefile(ctx,p):
    buffers.pop(p,None)
    return 0
class Calls(C.Structure):
    _fields_ = [('open',OPEN),('close',CLOSE)]
callbacks=Calls(openfile,closefile)
resolver=C.pointer(callbacks)
def check(src,stem,name,stage):
    data,err=P(),P()
    text=src.encode('utf8')
    cc=compile_blob(text,len(text),stem.encode('ascii'),None,C.byref(resolver),name.encode('ascii'),stage.encode('ascii'),
                  (1<<12)|(1<<15),0,C.byref(data),C.byref(err))
    binary=blobdata(data)
    errors=blobdata(err).rstrip(b'\0').decode('ascii','replace').strip()
    if errors:print(errors[:1200])
    print(stem,name,stage,len(binary),'OK' if cc>=0 else 'FAIL')
    return dict(name=stem,entry=name,stage=stage,bytes=len(binary),ok=cc>=0,log=errors)
def main():
    global shaderFolder
    proof=[]
    targets=sorted(HERE.glob('*.shader'))
    if '--actor' in sys.argv:targets.append(HERE.parent/'Actor.shader')
    for path in targets:
        shaderFolder=path.parent
        text=path.read_text('utf8')
        incl=''.join(re.findall('HLSLINCLUDE(.*?)ENDHLSL',text,re.S))
        for block in re.findall('HLSLPROGRAM(.*?)ENDHLSL',text,re.S):
            source=incl+block
            for kind,stage in [('vertex','vs_5_0'),('fragment','ps_5_0')]:
                name=re.search('#pragma '+kind+r'\s+(\w+)',block).group(1)
                cleaned=re.sub(' *#pragma .+','',source)
                define='#define SHADER_STAGE_'+kind.upper()+' 1\n'
                proof.append(check(PREFACE+define+cleaned,path.stem,name,stage))
    assert len(loaded)>15
    print('Includes',len(loaded))
    assert len(proof)>=12
    (ROOT/'Proof/LayerSky/URP.json').write_text(json.dumps(proof,indent=2),encoding='utf8')
    assert all(s['ok'] for s in proof)
if __name__=='__main__':main()
