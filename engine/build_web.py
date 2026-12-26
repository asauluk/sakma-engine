"""Pack the engine (WebAssembly) and its networks into docs/engine.js. Needs numpy and ziglang."""
import base64, json, os, subprocess, sys, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "docs", "engine.js")
NETS = ["net2", "net1"]  # Strong uses the first, Easier the second


def b64(data):
    return base64.b64encode(data).decode()


def half(array):
    return b64(np.asarray(array).astype(np.float16).tobytes())


with tempfile.TemporaryDirectory() as folder:
    wasm = os.path.join(folder, "fog.wasm")
    subprocess.check_call(
        [sys.executable, "-m", "ziglang", "c++", "-target", "wasm32-wasi", "-mexec-model=reactor", "-O3", "-msimd128",
         "-ffast-math", "-std=c++17", "-fno-exceptions", "-Dthread_local=", "-s", "-Wl,--export=malloc",
         "-Wl,--export-dynamic", os.path.join(HERE, "fog.cpp"), "-o", wasm])
    engine = b64(open(wasm, "rb").read())

nets = [half(np.load(f"{HERE}/nets/{name}.npz")["w"]) for name in NETS]
judge = np.load(f"{HERE}/nets/judge.npz")
judge = half(np.concatenate([judge["e"].ravel(), judge["b"], judge["o"], [judge["c"]]]))
with open(OUT, "w") as out:
    out.write("// Built by engine/build_web.py from engine/fog.cpp and engine/nets.\n")
    out.write(f"const ENGINE_WASM={json.dumps(engine)};\nconst NETS={json.dumps(nets)};\nconst JUDGE={json.dumps(judge)};\n")
print("Wrote", os.path.relpath(OUT))
