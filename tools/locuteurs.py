"""Locuteur de chaque boîte : état suivi le long du code de la scène.

A3(côté) = côté qui parle ; 9B(côté, perso) = portrait affiché ; 9C(côté, expr) = expression.
    python -I -B tools/locuteurs.py ROM_EU  -> échantillons par numéro de personnage
"""
import collections
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boites  # noqa: E402
import fas     # noqa: E402
import vm      # noqa: E402

PUSH = {0x09: lambda a: 0, 0x0A: lambda a: 1, 0x0B: lambda a: a[0], 0x0C: lambda a: a[0] - 256,
        0x0D: lambda a: struct.unpack('<H', a)[0]}


def appels(ins):
    out = {}
    for k, (p, op, a) in enumerate(ins):
        if op >= 0x80:
            n = a[0]
            args = []
            j = k - 1
            while len(args) < n and j >= 0 and ins[j][1] in PUSH:
                args.append(PUSH[ins[j][1]](ins[j][2]))
                j -= 1
            out[k] = (op, tuple(reversed(args)) if len(args) == n else None)
    return out


def locuteurs(d, s):
    """{indice instruction de début de boîte: (perso, expression)}"""
    ts, ins = boites.textes(d, s)
    ap = appels(ins)
    cote, perso, expr = 0, {0: None, 1: None}, {0: None, 1: None}
    res = {}
    debuts = {ts[b[0]][0] for b, al in boites.grouper(ts, ins)}
    for k in range(len(ins)):
        if k in ap and ap[k][1] is not None:
            op, a = ap[k]
            if op == 0xA3 and len(a) == 1:
                cote = a[0] & 1
            elif op == 0x9B and len(a) == 2:
                perso[a[0] & 1] = a[1]
            elif op == 0x9C and len(a) == 2:
                expr[a[0] & 1] = a[1]
        if k in debuts:
            res[k] = (perso[cote], expr[cote], cote)
    return res


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    d = open(sys.argv[1], 'rb').read()
    ex = collections.defaultdict(list)
    for s in vm.entrees(d):
        ts, ins = boites.textes(d, s)
        if not ts:
            continue
        loc = locuteurs(d, s)
        for b, al in boites.grouper(ts, ins):
            p = loc[ts[b[0]][0]]
            ex[p[0]].append('S%02d:%s' % (s['n'], ''.join(fas.lisible(ts[i][3]) for i in b)[:45]))
    for k in sorted(ex, key=lambda x: (x is None, x)):
        print(k, len(ex[k]), ' | '.join(ex[k][:: max(1, len(ex[k]) // 5)][:5]))


if __name__ == '__main__':
    main()
