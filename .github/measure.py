"""Opens every sample with the old and the new reader: are they faster, and is what comes out the same?"""
import glob, os, resource, subprocess, time
D = "cad/crates/app-exchange/tests/data"
def run(which, f, out):
    a = resource.getrusage(resource.RUSAGE_CHILDREN); t = time.time()
    r = subprocess.run([f"out/{which}", "open", f, out], capture_output=True, text=True)
    t = time.time() - t; b = resource.getrusage(resource.RUSAGE_CHILDREN)
    said = [l for l in r.stdout.splitlines() if not l.startswith("alive")]
    made = open(out, "rb").read() if os.path.exists(out) else b""
    if os.path.exists(out): os.remove(out)
    return t, b.ru_utime + b.ru_stime - a.ru_utime - a.ru_stime, r.returncode, said, made, r.stderr[-300:]
files = sorted(glob.glob(D + "/f3d/*.f3d") + glob.glob(D + "/f3z/*.f3z") + glob.glob(D + "/sldprt/*.SLDPRT"))
small, differ, lines = [0, 0], [], []
for f in files:
    n = os.path.basename(f)
    old, new, again = run("old", f, "out/a.cad"), run("new", f, "out/b.cad"), run("old", f, "out/c.cad")
    steady = old[4] == again[4]
    same = old[2:4] == new[2:4] and (old[4] == new[4] or not steady)
    if not same: differ.append(n + f" (exit {old[2]}/{new[2]}, words {old[3] == new[3]}, part {old[4] == new[4]}) {new[5]}")
    if not steady: lines.append(f"{n}: the old one does not write the same twice")
    if old[0] > 2: lines.append(f"{n}: old {old[0]:.1f} s and {again[0]:.1f} s ({old[1]/old[0]:.1f} cores), new {new[0]:.1f} s ({new[1]/new[0]:.1f} cores), the same: {same}")
    else: small[0] += min(old[0], again[0]); small[1] += new[0]
    print(n, f"old {old[0]:.2f} new {new[0]:.2f} again {again[0]:.2f} same {same}")
lines.insert(0, f"{len(files)} files on {os.cpu_count()} cores; those under 2 s together: old {small[0]:.2f} s, new {small[1]:.2f} s; different results: {len(differ)}")
for l in (lines + differ)[:9]: print("::notice title=measured::" + l.replace("\n", " "))
