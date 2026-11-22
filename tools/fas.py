"""Faselei! : lecture des ROM EU/JP (archive de scènes 0x54000, codage des caractères).

    python -I -B tools/fas.py ROM_EU ROM_JP   -> out/scenes_en_jp.tsv + résumé
"""
import struct
import sys

ARCH = 0x54000

# --- codes caractères (police 8x8 1 bit/pixel) ---
# 0x00-0x5E : ASCII - 0x20 ; 0xB0 = espace (EU) / blanc (JP)
JP = {}
_r6 = '⁉。「」、・ヲァィゥェォャュョッ'
_r7 = 'ーアイウエオカキクケコサシスセソ'
_r8 = 'タチツテトナニヌネノハヒフヘホマ'
_r9 = 'ミムメモヤユヨラリルレロワン〜ヱ'
_ra = 'ヺヴ♡♪×※をぁぃぅぇぉゃゅょっ'
_rb = '　あいうえおかきくけこさしすせそ'
_rc = 'たちつてとなにぬねのはひふへほま'
_rd = 'みむめもやゆよらりるれろわん■★'
_re = 'ガギグゲゴザジズゼゾダヂヅデドバ'
_rf = 'ビブベボパピプペポ'
for base, s in ((0x60, _r6), (0x70, _r7), (0x80, _r8), (0x90, _r9), (0xA0, _ra),
                (0xB0, _rb), (0xC0, _rc), (0xD0, _rd), (0xE0, _re), (0xF0, _rf)):
    for i, ch in enumerate(s):
        JP[base + i] = ch
JPFF = {}
for i, ch in enumerate('がぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽ'):
    JPFF[0x10 + i] = ch


def lisible(b, jp=False):
    out = []
    i = 0
    while i < len(b):
        c = b[i]
        if c == 0xFF and i + 1 < len(b):
            n = b[i + 1]
            out.append(JPFF.get(n, '{FF%02X}' % n))
            i += 2
            continue
        if c == 0x00:
            out.append('¶')
        elif c == 0xB0:
            out.append('　' if jp else ' ')
        elif c < 0x5F:
            out.append(chr(c + 0x20))
        elif jp and c in JP:
            out.append(JP[c])
        else:
            out.append('{%02X}' % c)
        i += 1
    return ''.join(out)


def scenes(d):
    """[(n°, adresse entrée, base code, adresse bloc texte, fin, [(adresse, octets)])]"""
    n = struct.unpack_from('<H', d, ARCH + 2)[0]
    offs = struct.unpack_from('<%dI' % n, d, ARCH + 4)
    B = ARCH + 4 + 4 * n
    starts = [B + o for o in offs]
    res = []
    for i, e in enumerate(starts):
        _, ta, tb = struct.unpack_from('<3H', d, e)
        base = e + 6
        fin = starts[i + 1] if i + 1 < n else None
        txt = base + ta
        chaines = []
        if fin is None:
            # dernière scène : jusqu'à 0xFF de remplissage
            fin = txt
            while d[fin:fin + 16] != b'\xff' * 16:
                fin += 1
        p = txt
        while p < fin:
            q = d.index(b'\x00', p)
            chaines.append((p, d[p:q]))
            p = q + 1
        res.append((i, e, base, txt, fin, chaines))
    return res


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    en = open(sys.argv[1], 'rb').read()
    jp = open(sys.argv[2], 'rb').read()
    se, sj = scenes(en), scenes(jp)
    tot = [0, 0, 0]
    lignes = ['scene\tn\tadr_en\tEN\tJP']
    for a, b in zip(se, sj):
        ok = len(a[5]) == len(b[5])
        print('scène %2d  EN %3d chaînes (%5d o)  JP %3d chaînes (%5d o) %s' % (
            a[0], len(a[5]), a[4] - a[3], len(b[5]), b[4] - b[3], '' if ok else '  ⚠ ÉCART'))
        tot[0] += len(a[5]); tot[1] += len(b[5]); tot[2] += ok
        for k in range(max(len(a[5]), len(b[5]))):
            ce = a[5][k] if k < len(a[5]) else (0, b'')
            cj = b[5][k] if k < len(b[5]) else (0, b'')
            lignes.append('%d\t%d\t%06X\t%s\t%s' % (a[0], k, ce[0], lisible(ce[1]), lisible(cj[1], True)))
    print('total EN %d JP %d, scènes alignées %d/%d' % (tot[0], tot[1], tot[2], len(se)))
    out = sys.argv[3] if len(sys.argv) > 3 else 'out/scenes_en_jp.tsv'
    open(out, 'w', encoding='utf-8').write('\n'.join(lignes) + '\n')


if __name__ == '__main__':
    main()
