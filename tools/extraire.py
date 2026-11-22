"""Catalogue des textes de scènes EN + japonais aligné.

    python -I -B tools/extraire.py ROM_EU ROM_JP [out/catalogue.tsv]

Unité = morceau du bloc texte entre deux renvois (instruction 19) consécutifs.
Alignement JP : comparaison des suites d'instructions EN/JP (difflib), les renvois 19 appariés
donnent l'unité JP correspondante ; sinon les unités JP de la zone remplacée (contexte).
Scènes : EN 29/30/31/32 = JP 30/31/32/29 (ordre différent dans l'archive).
"""
import difflib
import struct
import sys

sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import fas  # noqa: E402
import vm   # noqa: E402
import build  # noqa: E402

EN2JP = {i: i for i in range(33)}
EN2JP.update({29: 30, 30: 31, 31: 32, 32: 29})


def unites(d, s):
    """{offset: (fin, octets)} des unités texte, + liste des instructions."""
    ins, ok = vm.decode(d, s)
    assert ok
    txt = s['base'] + s['ta']
    fin = build.fin_scene(d, s)
    long_txt = fin - txt
    refs = sorted({struct.unpack('<H', ins[k][2])[0] for k in vm.refs_texte(ins)})
    assert not refs or refs[-1] < long_txt
    u = {}
    for k, r in enumerate(refs):
        f = refs[k + 1] if k + 1 < len(refs) else long_txt
        u[r] = d[txt + r:txt + f]
    return u, ins, long_txt


def jeton(op, a):
    if op == 0x19:
        return (op, 'T')
    if op in (0x1A, 0x1B):
        return (op, 'C')
    return (op, bytes(a))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    en = open(sys.argv[1], 'rb').read()
    jp = open(sys.argv[2], 'rb').read()
    sortie = sys.argv[3] if len(sys.argv) > 3 else 'out/catalogue.tsv'
    se, sj = vm.entrees(en), vm.entrees(jp)
    lignes = ['id\tscene\toffset\tnb_renvois\tEN\tJP']
    total = [0, 0, 0, 0]
    for s in se:
        ue, ie, le = unites(en, s)
        if not ue:
            continue
        uj, ij, lj = unites(jp, sj[EN2JP[s['n']]])
        a = [jeton(op, x) for p, op, x in ie]
        b = [jeton(op, x) for p, op, x in ij]
        sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
        jp_de = {}   # offset EN -> liste offsets JP
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            re_ = [struct.unpack('<H', ie[i][2])[0] for i in range(i1, i2) if ie[i][1] == 0x19]
            rj = [struct.unpack('<H', ij[j][2])[0] for j in range(j1, j2) if ij[j][1] == 0x19]
            if tag == 'equal':
                for x, y in zip(re_, rj):
                    jp_de.setdefault(x, [])
                    if y not in jp_de[x]:
                        jp_de[x].append(y)
            else:
                for x in re_:
                    jp_de.setdefault(x, [])
                    for y in rj:
                        if y not in jp_de[x]:
                            jp_de[x].append(y)
        nref = {}
        for p, op, x in ie:
            if op == 0x19:
                r = struct.unpack('<H', x)[0]
                nref[r] = nref.get(r, 0) + 1
        for k, (r, b_) in enumerate(sorted(ue.items())):
            js = [y for y in jp_de.get(r, []) if y in uj]
            jtxt = ' ‖ '.join(fas.lisible(uj[y][:-1] if uj[y].endswith(bytes(1)) else uj[y], True) for y in js)
            lignes.append('S%02dU%03d\t%d\t%04X\t%d\t%s\t%s' % (
                s['n'], k, s['n'], r, nref.get(r, 0), fas.lisible(b_[:-1] if b_.endswith(bytes(1)) else b_),
                jtxt))
            total[0] += 1
            total[1] += len(b_)
            total[2] += bool(js)
    open(sortie, 'w', encoding='utf-8').write('\n'.join(lignes) + '\n')
    print('unités %d, octets EN %d, avec japonais %d' % (total[0], total[1], total[2]))


if __name__ == '__main__':
    main()
