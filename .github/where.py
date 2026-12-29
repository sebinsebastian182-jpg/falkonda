"""Which functions the samples of perf were taken in, by themselves and with all they call."""
import collections, re, sys
def short(s):
    s = re.sub(r"\+0x[0-9a-f]+$", "", s.strip()); s = re.sub(r"::h[0-9a-f]{16}$", "", s)
    for _ in range(6): s = re.sub(r"<[^<>]*>", "", s)
    return s.strip(":")[-90:]
own, withall, pairs, n, stack = collections.Counter(), collections.Counter(), collections.Counter(), 0, []
def end():
    global n, stack
    if stack:
        n += 1; own[stack[0]] += 1
        for f in set(stack): withall[f] += 1
    stack = []
for l in open(sys.argv[1], encoding="utf-8", errors="replace"):
    if not l.strip(): end()
    elif re.match(r"\s+[0-9a-f]{6,}\s", l): stack.append(short(l.split(None, 1)[1]) if len(l.split(None, 1)) > 1 else "?")
end()
dull = re.compile(r"^(core|std|rayon|rayon_core|alloc|__|_start|clone|start_thread|main|\[unknown)|catch_unwind|call_once|FnOnce")
def tell(title, c, most, keep=lambda f: True):
    l = [f"{100 * v / max(n, 1):5.1f} %  {f}" for f, v in c.most_common(900) if keep(f)][:most]
    print("\n".join([title] + l)); print(f"::notice title={title}::" + "%0A".join(x.replace("%", "%25") for x in l))
print(n, "samples")
tell(f"by themselves ({n} samples)", own, 32)
tell("with all they call, the program", withall, 45, lambda f: re.search(r"app_|kern_", f) and not dull.search(f))
tell("with all they call, the kernel", withall, 55, lambda f: "occt" in f and not dull.search(f))
