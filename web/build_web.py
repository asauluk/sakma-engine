"""Pack the engine (WebAssembly) and networks into web/engine.js. build_web.py net.npz "Label|Note" [net2 "Label|Note"]"""
import sys,subprocess,base64,json,numpy as np
subprocess.check_call([sys.executable,'-m','ziglang','c++','-target','wasm32-wasi','-mexec-model=reactor','-O3','-msimd128','-ffast-math','-std=c++17','-fno-exceptions','-Dthread_local=','-s','-Wl,--export=malloc','-Wl,--export-dynamic','../engine/fog.cpp','-o','/tmp/fog.wasm'])
b=lambda x:base64.b64encode(x).decode(); a=sys.argv[1:]
with open('engine.js','w') as h:
    h.write('// Built by build_web.py from fog.cpp (own code) and self-play networks (half-precision weights).\n')
    h.write('const KNOWS='+json.dumps([s.split('|') for s in a[1::2]])+';\nconst ENGINE_WASM="'+b(open('/tmp/fog.wasm','rb').read())+'";\nconst NETS='+json.dumps([b(np.load(p)['w'].astype(np.float16).tobytes()) for p in a[::2]])+';\n')
