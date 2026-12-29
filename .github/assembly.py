"""An assembly of many files, put together from the samples: opened with the old and the new reader."""
import glob, hashlib, os, resource, shutil, struct, subprocess, time, zlib
D = "cad/crates/app-exchange/tests/data/sldprt"
def block(section, inside):
    c = zlib.compressobj(6, zlib.DEFLATED, -15); small = c.compress(inside) + c.flush()
    return bytes([0x14, 0, 6, 0, 8, 0]) + struct.pack("<5I", 0x42, zlib.crc32(inside), len(small), len(inside), len(section)) + bytes(((b << 4) | (b >> 4)) & 255 for b in section.encode()) + small
def assembly(folder, files, each):
    shutil.rmtree(folder, ignore_errors=True); os.makedirs(folder + "/parts")
    l = sorted(glob.glob(D + "/*.SLDPRT")); heads, models, refs, n = [], [], [], 10
    for i in range(files):
        shutil.copy(l[i % len(l)], f"{folder}/parts/P{i}.SLDPRT")
        f, m = n, n + 1; n += 2
        heads.append(f'<swFile id="{f}" swDocType="PART" swPath="C:\\work\\parts\\P{i}.SLDPRT"/>')
        models.append(f'<swModel id="{m}" swName="P{i}" swConfigurationName="Default" swFileRef="{f}"/>')
        for k in range(each): refs.append((i, k, m))
    r = "".join(f'<swReference id="{n + q}" swName="P{i}" swReferenceNumber="{k + 1}" swModelRef="{m}" swSuppressed="NO" swHidden="NO" swIsVirtualComponent="NO" swTransform="1 0 0 0 0 1 0 0 0 0 1 0 {i * 0.3} {k * 0.3} 0 1"/>' for q, (i, k, m) in enumerate(refs))
    t = f'<?xml version="1.0" encoding="UTF-8"?><swSolidWorks xmlns="http://www.solidworks.com/sw2003/schema" swVersion="17000"><swHeader><swFile id="3" swDocType="ASSEMBLY" swPath="C:\\work\\Top.SLDASM"/>{"".join(heads)}</swHeader><swModelList>{"".join(models)}<swModel id="2" swName="Top" swConfigurationName="Default" swFileRef="3">{r}</swModel></swModelList><swConfigurationList><swConfiguration id="1" swName="Default" swMostRecentConfiguration="YES" swModelRef="2"/></swConfigurationList></swSolidWorks>'
    open(folder + "/Top.SLDASM", "wb").write(struct.pack("<I", 1) + struct.pack(">I", 4) + block("swXmlContents/COMPINSTANCETREE", t.encode()))
def run(which, folder):
    out = f"out/{which}.cad"; t0 = time.time(); last, said = 0, []
    p = subprocess.Popen([f"out/{which}", "open", folder + "/Top.SLDASM", out], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for l in p.stdout:
        if l.startswith("at"): last = time.time() - t0
        elif not l.startswith("alive"): said.append(l)
    _, st, u = os.wait4(p.pid, 0); t = time.time() - t0
    return t, last, u.ru_utime + u.ru_stime, u.ru_maxrss / 1024, hashlib.md5(open(out, "rb").read()).hexdigest()[:8] if os.path.exists(out) else "nothing", hashlib.md5("".join(said).encode()).hexdigest()[:8], (said or [""])[-1].strip()[:120]
for files, each in ((50, 1), (200, 1), (200, 4)):
    f = f"out/asm{files}x{each}"; assembly(f, files, each)
    for w in ("old", "new"):
        t, last, cpu, mb, part, words, end = run(w, f)
        print(f"::notice title=assembly::{files} files, {files * each} components, {w}: {t:.1f} s (last file began after {last:.1f} s), {cpu / t:.1f} cores, {mb:.0f} MB, part {part}, words {words}: {end}")
