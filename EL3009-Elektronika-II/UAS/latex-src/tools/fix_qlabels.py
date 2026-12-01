#!/usr/bin/env python3
r"""Normalisasi label transistor: tempatkan $Q_n$ di tengah garis D-S, di sisi berlawanan gate.

Pemakaian: python3 tools/fix_qlabels.py modul-04 [dok lain ...]
Transistor dengan xscale=-1 (gate di kanan) diberi label di kiri; selainnya di kanan.
"""
import re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
TR = re.compile(r"node\[([^\]]*\b(?:nmos|pmos|nfet|pfet|npn|pnp)\b[^\]]*)\]\s*\((Q[\w]*)\)")
ENV = re.compile(r"\\begin\{circuitikz\}.*?\\end\{circuitikz\}", re.S)


def fix_env(env):
    side = {}
    for m in TR.finditer(env):
        opts, name = m.group(1), m.group(2)
        side[name] = "left" if "xscale=-1" in opts else "right"
    n = 0
    for name, sd in side.items():
        num = name[1:]
        sub = num if len(num) <= 1 else "{" + num + "}"
        lab = re.compile(r"\\node\[[^\]]*\]\s*at\s*\(" + re.escape(name) + r"\.\w+\)\s*\{\$Q_\{?" + re.escape(num) + r"\}?\$\};")
        rep = rf"\node[{sd}=3pt, sedra label] at ($({name}.D)!0.5!({name}.S)$) {{$Q_{sub}$}};"
        if name.startswith("Q") and any(k in env for k in ("npn", "pnp")) and re.search(r"node\[[^\]]*\b(npn|pnp)\b[^\]]*\]\s*\(" + re.escape(name) + r"\)", env):
            rep = rep.replace(".D)", ".C)").replace(".S)", ".E)")
        env, k = lab.subn(lambda _m: rep, env)
        n += k
    return env, n


for doc in sys.argv[1:]:
    p = ROOT / f"{doc}.tex"
    s = p.read_text(encoding="utf-8")
    tot = 0
    out, last = [], 0
    for m in ENV.finditer(s):
        e, k = fix_env(m.group(0))
        out.append(s[last:m.start()]); out.append(e); last = m.end(); tot += k
    out.append(s[last:])
    p.write_text("".join(out), encoding="utf-8")
    print(f"{doc}: {tot} label dinormalisasi")
