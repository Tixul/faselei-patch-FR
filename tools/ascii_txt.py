"""Textes HORS scènes (bloc 0x4B000-0x54000) : ASCII en EN, JIS X 0201 en JP.

    python -I -B tools/ascii_txt.py ROM_EU ROM_JP [out/catalogue_ascii.tsv]

- Chaînes terminées par 00, désignées par des pointeurs u32 absolus (0x24Bxxx..0x253xxx)
  rangés dans des tables (suites de pointeurs) ou isolés dans le code.
- Appariement EN/JP : suites de « tables » (longueurs des suites de pointeurs) alignées par
  difflib ; tables égales -> chaînes appariées élément par élément.
- Codes : `$` ligne, `%...` comme les scènes ; JP : 0xA1-0xDF = kana JIS X 0201 (hiragana par
  défaut, katakana entre { et }), ﾞ ﾟ séparés.

Colonnes : id (A + adresse fichier EN), table, rang, nb_ptr, larg_max (plus longue ligne EN de la
table), lignes_max, EN, JP.
"""
import difflib
import os
import struct
import sys

BANQUE = (0x4B000, 0x54000)
CODE = (0x0, 0x54000)

KANA = '｡｢｣､･をぁぃぅぇぉゃゅょっーあいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわん゛゜'
KATA = '｡｢｣､･ヲァィゥェォャュョッーアイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワン゛゜'


def lisible_jp(b):
    out, kata = [], False
    for c in b:
        if c == 0x7B:
            kata = True
            continue
        if c == 0x7D:
            kata = False
            continue
        if 0xA1 <= c <= 0xDF:
            out.append((KATA if kata else KANA)[c - 0xA1])
        elif 0x20 <= c < 0x7F:
            out.append(chr(c))
        else:
            out.append('{%02X}' % c)
    s = ''.join(out)
    # recomposer les sonores
    import unicodedata
    s = s.replace('゛', '゙').replace('゜', '゚')
    return unicodedata.normalize('NFC', s)


def lisible_en(b):
    return ''.join(chr(c) if 0x20 <= c < 0x7F else '{%02X}' % c for c in b)


def pointeurs(d):
    """[(position, cible fichier)] de tous les u32 visant le début d'une chaîne de la banque."""
    lo, hi = BANQUE[0] + 0x200000, BANQUE[1] + 0x200000
    cand = {}
    for i in range(CODE[0], CODE[1] - 3):
        v = d[i] | d[i + 1] << 8 | d[i + 2] << 16 | d[i + 3] << 24
        if lo <= v < hi and d[v - 0x200000] != 0:
            cand[i] = v - 0x200000
    out = []
    for i, t in sorted(cand.items()):
        # chaîne précédée de 00, ou pointeur rangé dans une table (voisin à ±4 aussi candidat) :
        # certaines chaînes d'aide sont précédées d'un octet parasite (« ASanchan… », « RAnother… »)
        if d[t - 1] == 0 or (i - 4) in cand or (i + 4) in cand:
            out.append((i, t))
    return out


def tables(ptrs):
    """Regroupe les pointeurs consécutifs (pas de 4) en tables : [(début, [cibles])]."""
    out = []
    for i, t in ptrs:
        if out and i == out[-1][2] + 4:
            out[-1][1].append(t)
            out[-1][2] = i
        else:
            out.append([i, [t], i])
    return [(a, b) for a, b, c in out]


def chaine(d, t):
    return d[t:d.index(b'\x00', t)]


def lisible_ok(b, jp):
    """Vraie chaîne de texte (pas des octets de table) ?"""
    if len(b) < 2:
        return False
    bons = sum(1 for c in b if 0x20 <= c < 0x7F or (jp and 0xA1 <= c <= 0xDF))
    return bons >= 0.9 * len(b) and any(0x41 <= c <= 0x7A or (jp and 0xA1 <= c <= 0xDF) for c in b)


def jeton(s):
    """Forme d'une chaîne pour l'alignement par ordre : préfixe de réplique de combat, Lv, nb de lignes."""
    import re
    m = re.match(r'([A-Z\[])([0-3])', s)
    if m:
        return 'Q' + m.group(0)
    if s.startswith('Lv'):
        return 'LV' + s[2:3]
    n = s.count('$')
    return 'L%d' % min(n, 4)


def apparier(en, jp):
    """Appariement EN -> JP par ORDRE des chaînes pointées dans la banque (difflib sur la forme)."""
    def liste(d, est_jp):
        cibles = sorted({t for i, t in pointeurs(d)})
        out = []
        for t in cibles:
            b = chaine(d, t)
            if lisible_ok(b, est_jp):
                out.append((t, jeton(lisible_jp(b) if est_jp else lisible_en(b))))
        return out
    # 1) tables de même longueur dans le même ordre (grandes listes d'objets) : fiable
    te, tj = tables(pointeurs(en)), tables(pointeurs(jp))
    grand = {}
    lte = [(a, b) for a, b in te if len(b) >= 3]
    ltj = [(a, b) for a, b in tj if len(b) >= 3]
    smt = difflib.SequenceMatcher(None, [len(b) for a, b in lte], [len(b) for a, b in ltj], autojunk=False)
    for tag, i1, i2, j1, j2 in smt.get_opcodes():
        if tag == 'equal':
            for a, b in zip(range(i1, i2), range(j1, j2)):
                for x, y in zip(lte[a][1], ltj[b][1]):
                    grand[x] = {y}
    le, lj = liste(en, False), liste(jp, True)
    sm = difflib.SequenceMatcher(None, [x[1] for x in le], [x[1] for x in lj], autojunk=False)
    jp_de = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for a, b in zip(range(i1, i2), range(j1, j2)):
                jp_de.setdefault(le[a][0], set()).add(lj[b][0])
        elif i2 > i1 and j2 > j1:
            n, m = i2 - i1, j2 - j1
            for k in range(n):
                a0 = (k * m) // n
                a1 = max(a0 + 1, -(-((k + 1) * m) // n))
                for b in range(j1 + a0, j1 + min(a1, m)):
                    jp_de.setdefault(le[i1 + k][0], set()).add(lj[b][0])
    # (tables de même longueur : appariement FAUX à l'essai, abandonné)
    apparier.surs = set()
    return jp_de


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    en = open(sys.argv[1], 'rb').read()
    jp = open(sys.argv[2], 'rb').read()
    sortie = sys.argv[3] if len(sys.argv) > 3 else 'out/catalogue_ascii.tsv'
    te, tj = tables(pointeurs(en)), tables(pointeurs(jp))
    jp_de = apparier(en, jp)
    # chaînes EN : toutes les cibles + table d'appartenance (première rencontrée)
    info = {}
    nptr = {}
    for n, (pos, cibles) in enumerate(te):
        for r, t in enumerate(cibles):
            nptr[t] = nptr.get(t, 0) + 1
            info.setdefault(t, (n, r))
    # largeur permise par table
    larg, nlig = {}, {}
    for n, (pos, cibles) in enumerate(te):
        ls = [l for t in cibles for l in chaine(en, t).split(b'$')]
        larg[n] = max(len(l) for l in ls)
        nlig[n] = max(chaine(en, t).count(b'$') + 1 for t in cibles)
    lignes = ['id\ttable\trang\tnb_ptr\tlarg_max\tlignes_max\tEN\tJP']
    nb = [0, 0, 0]
    for t in sorted(info):
        n, r = info[t]
        js = sorted(jp_de.get(t, ()))
        lignes.append('A%05X\tT%03d@%05X\t%d\t%d\t%d\t%d\t%s\t%s' % (
            t, n, te[n][0], r, nptr[t], larg[n], nlig[n], lisible_en(chaine(en, t)),
            ' ‖ '.join(lisible_jp(chaine(jp, y)) for y in js)))
        nb[0] += 1
        nb[1] += bool(js)
        nb[2] += len(chaine(en, t))
    tmp = sortie + '.tmp'
    open(tmp, 'w', encoding='utf-8').write('\n'.join(lignes) + '\n')
    os.replace(tmp, sortie)
    print('chaînes %d (avec japonais %d), caractères %d, tables EN %d / JP %d' % (
        nb[0], nb[1], nb[2], len(te), len(tj)))


if __name__ == '__main__':
    main()
