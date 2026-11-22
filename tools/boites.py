"""Boîtes de dialogue des scènes, au niveau des INSTRUCTIONS, avec le japonais aligné.

    python -I -B tools/boites.py ROM_EU ROM_JP [out/boites.tsv]

Une ligne = une instruction `19 off` consommée par l'appel AA (afficher) ; plusieurs instructions
peuvent renvoyer à la même chaîne (171 chaînes partagées en EN) : on travaille donc par instruction.
Boîte = instructions AA successives (ordre du code) jusqu'à une chaîne finissant par %#.
Instructions lues par A6/AB = CHOIX (une par boîte).
Identifiant d'une boîte : SxxPyyyy = scène + position (dans le code) de sa première instruction 19.

Colonnes : id, nb_lignes, type, scene, EN, JP, alerte (SAUT si un saut/appel 1A/1B est entre
deux lignes de la boîte).
"""
import difflib
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build     # noqa: E402
import extraire  # noqa: E402
import fas       # noqa: E402
import vm        # noqa: E402


def textes(d, s):
    """[(indice instruction, position, offset, octets sans 00, appel)] dans l'ordre du code."""
    ins, ok = vm.decode(d, s)
    assert ok
    txt = s['base'] + s['ta']
    out = []
    for k in vm.refs_texte(ins):
        r = struct.unpack('<H', ins[k][2])[0]
        ap = next(ins[j][1] for j in range(k + 1, min(k + 5, len(ins))) if ins[j][1] >= 0x80)
        e = d.index(bytes(1), txt + r)
        out.append((k, ins[k][0], r, d[txt + r:e], ap))
    return out, ins


def fin_boite(b):
    return b'\x05\x03' in b[-6:]


def grouper(ts, ins):
    """Listes d'indices dans ts + alerte."""
    boites, cur = [], []
    for i, t in enumerate(ts):
        if t[4] != 0xAA:
            if cur:
                boites.append(cur)
                cur = []
            boites.append([i])
            continue
        if cur:
            entre = [ins[j][1] for j in range(ts[cur[-1]][0] + 1, t[0])]
            if entre != [0xAA, 0x03]:          # autre chose que « afficher, dépiler » : nouvelle boîte
                boites.append(cur)
                cur = []
        cur.append(i)
        if fin_boite(t[3]):
            boites.append(cur)
            cur = []
    if cur:
        boites.append(cur)
    res = []
    for b in boites:
        alerte = ''
        for a, c in zip(b, b[1:]):
            if any(ins[j][1] in (0x1A, 0x1B) for j in range(ts[a][0] + 1, ts[c][0])):
                alerte = 'SAUT'
        res.append((b, alerte))
    return res


def charger(en, jp):
    """Pour chaque scène EN : (scène, ts_en, boîtes_en, ts_jp, boîtes_jp, jp_de)."""
    se, sj = vm.entrees(en), vm.entrees(jp)
    res = []
    for s in se:
        te, ie = textes(en, s)
        if not te:
            continue
        tj, ij = textes(jp, sj[extraire.EN2JP[s['n']]])
        be, bj = grouper(te, ie), grouper(tj, ij)
        k2te = {t[0]: i for i, t in enumerate(te)}
        k2tj = {t[0]: i for i, t in enumerate(tj)}
        a = [extraire.jeton(op, x) for p, op, x in ie]
        b_ = [extraire.jeton(op, x) for p, op, x in ij]
        sm = difflib.SequenceMatcher(None, a, b_, autojunk=False)
        jp_de = {}
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            re_ = [k2te[i] for i in range(i1, i2) if i in k2te]
            rj = [k2tj[j] for j in range(j1, j2) if j in k2tj]
            if tag == 'equal':
                for x, y in zip(re_, rj):
                    jp_de.setdefault(x, set()).add(y)
            elif rj and re_:
                n, m = len(re_), len(rj)
                for i, x in enumerate(re_):
                    a0 = (i * m) // n
                    a1 = max(a0 + 1, -(-((i + 1) * m) // n))
                    jp_de.setdefault(x, set()).update(rj[a0:a1])
        res.append((s, te, be, tj, bj, jp_de))
    return res


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    en = open(sys.argv[1], 'rb').read()
    jp = open(sys.argv[2], 'rb').read()
    sortie = sys.argv[3] if len(sys.argv) > 3 else 'out/boites.tsv'
    out = ['id\tnb_lignes\ttype\tscene\tEN\tJP\talerte']
    nb = [0, 0, 0, 0]
    for s, te, be, tj, bj, jp_de in charger(en, jp):
        boite_de_j = {}
        for n, (b, al) in enumerate(bj):
            for i in b:
                boite_de_j[i] = n
        for b, alerte in be:
            typ = 'CHOIX' if te[b[0]][4] == 0xA6 else 'BOITE'
            txt_en = ''.join(fas.lisible(te[i][3]) for i in b)
            nj = sorted({boite_de_j[y] for i in b for y in jp_de.get(i, ())})
            txt_jp = ' ‖ '.join(''.join(fas.lisible(tj[i][3], True) for i in bj[n][0]) for n in nj)
            out.append('S%02dP%04X\t%d\t%s\t%d\t%s\t%s\t%s' % (
                s['n'], te[b[0]][1], len(b), typ, s['n'], txt_en, txt_jp, alerte))
            nb[0] += 1
            nb[1] += bool(nj)
            nb[2] += len(txt_en)
            nb[3] += bool(alerte)
    tmp = sortie + '.tmp'
    open(tmp, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    os.replace(tmp, sortie)
    print('boîtes %d (avec japonais %d), caractères EN %d, alertes SAUT %d' % tuple(nb))


if __name__ == '__main__':
    main()
