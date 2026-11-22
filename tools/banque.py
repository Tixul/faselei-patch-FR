"""Texte HORS scènes (banque 0x4B000-0x54000) : encodage, mise en forme, placement.

Encodage (convertisseur du jeu 0x203C9C) : ASCII 0x21-0x7E -> code - 0x20 ; espace -> 0xB0 ;
octets 0xA1-0xDF = kana ; `{` = mode katakana (code = octet - 0x40), `}` = retour hiragana.
Nos accents (police 0x80-0x91, posés sur des katakana) s'écrivent donc `{` + (code + 0x40) + `}`.
Placement : sur place si la chaîne française tient dans l'anglaise, sinon copie sur la puce 2 et
réécriture de TOUS les pointeurs u32 vers la chaîne (ascii_txt.pointeurs).
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ascii_txt as A   # noqa: E402
import police_fr        # noqa: E402


class Erreur(Exception):
    pass


def encode(txt):
    out = bytearray()
    kata = False
    i = 0
    while i < len(txt):
        ch = txt[i]
        if ch == '{':
            j = txt.index('}', i)
            v = int(txt[i + 1:j], 16)
            if kata:
                out.append(0x7D)
                kata = False
            out.append(v)
            i = j + 1
            continue
        code = police_fr.ACCENTS.get(ch)
        if code is not None and code >= 0x61:
            if not kata:
                out.append(0x7B)
                kata = True
            out.append(code + 0x40)
        else:
            if kata:
                out.append(0x7D)
                kata = False
            if code is not None:            # « … » etc. : code < 0x61 -> ASCII
                out.append(code + 0x20)
            elif ch == ' ':
                out.append(0x20)
            elif 0x20 <= ord(ch) <= 0x7E and ch not in '{}':
                out.append(ord(ch))
            else:
                raise Erreur('caractère non codable %r dans %r' % (ch, txt))
        i += 1
    if kata:
        out.append(0x7D)
    return bytes(out)


def visible(s):
    """Largeur affichée d'un morceau (codes % sans largeur, %d/%s comptés 3)."""
    s = re.sub(r'%[0-9]*[ds]', 'xxx', s)
    s = re.sub(r'%(t\d+|w\d+|N\d|[!#.$H])', '', s)
    return len(s)


def mettre_en_forme(txt, larg, nlig):
    """Coupe aux espaces à `larg` ; `/` ou `$` = retour voulu. Renvoie (texte, avertissements)."""
    txt = re.sub(r'[   ]+([?!:;»])', r'\1', txt)
    if nlig <= 1:
        return txt, ([] if visible(txt) <= larg else ['trop long : %d > %d' % (visible(txt), larg)])
    lignes = []
    for para in re.split(r'/|\$(?!\d)', txt):
        cur = ''
        for mot in para.split(' '):
            if not mot:
                continue
            essai = (cur + ' ' + mot) if cur else mot
            if visible(essai) <= larg:
                cur = essai
            else:
                if cur:
                    lignes.append(cur)
                cur = mot
        lignes.append(cur)
    av = []
    if any(visible(l) > larg for l in lignes):
        av.append('mot trop long pour %d colonnes' % larg)
    if len(lignes) > nlig:
        av.append('trop long : %d lignes (max %d)' % (len(lignes), nlig))
    return '$'.join(lignes), av


PREFIXE = re.compile(r'^[A-Z\[][0-3]')


def places(en):
    """{cible: (largeur, lignes)} : max de la table anglaise, plafonné à 12 x 4 pour les textes
    sur plusieurs lignes (les fenêtres coupent d'elles-mêmes à 12). Préfixe de réplique exclu."""
    larg = {}
    for pos, cs in A.tables(A.pointeurs(en)):
        ls = []
        for t in cs:
            s = A.chaine(en, t)
            s = s[2:] if PREFIXE.match(s.decode('latin-1')) else s
            ls += s.split(b'$')
        lm = max(len(l) for l in ls)
        nl = max(A.chaine(en, t).count(b'$') + 1 for t in cs)
        for t in cs:
            a, b = larg.get(t, (0, 0))
            larg[t] = (max(a, lm), max(b, nl))
    for t in (0x50258, 0x5025E, 0x50266, 0x5027E, 0x50286, 0x50272, 0x5026E, 0x50276):
        if t in larg:
            larg[t] = (max(larg[t][0], 8), 1)      # fabricants : noms japonais (Kajimoto, Kobelski)
    for t, (a, b) in list(larg.items()):
        if b > 1:
            larg[t] = (min(a, 12), min(b, 4))
    return larg


def preparer(ident, fr, en, pl):
    """Texte français -> (octets avec 00 final, avertissements)."""
    t = int(ident[1:], 16)
    orig = A.chaine(en, t)
    lm, nl = pl.get(t, (len(orig), orig.count(b'$') + 1))
    if t not in pl and nl > 1:
        lm, nl = 12, 4                      # chaîne du code sur plusieurs lignes : fenêtre 12 x 4
    pre = ''
    m = PREFIXE.match(fr)
    if m and PREFIXE.match(orig.decode('latin-1')):
        pre, fr = m.group(0), fr[2:]
    txt, av = mettre_en_forme(fr, lm, nl)
    return encode(pre + txt) + bytes(1), av


def pushs(en):
    """{cible fichier: [positions du motif 0B 24 00 0B lo hi]} (chaînes désignées par le code)."""
    out = {}
    # mot haut 0x0024 (fichier 0x4xxxx) ou 0x0025 (fichier 0x5xxxx, ex. « MAP %02d » 0x51986)
    for m in re.finditer(rb'\x0b([\x24\x25])\x00\x0b(..)', en[:0x48000], re.S):
        t = int.from_bytes(m.group(2), 'little') + (m.group(1)[0] - 0x20) * 0x10000
        if 0x4B000 <= t < 0x54000:
            out.setdefault(t, []).append(m.start())
    # lda reg,(adr24) : F2 lo mid 24 3r  -> position négative (réécrire 3 octets à pos+1)
    for m in re.finditer(rb'\xf2(..)\x24[\x30-\x37]', en[:0x48000], re.S):
        t = int.from_bytes(m.group(1), 'little') + 0x40000
        if 0x4B000 <= t < 0x54000:
            out.setdefault(t, []).append(-(m.start() + 1))
    return out


def appliquer(r, en, trad, libre, avert):
    """Écrit les traductions de la banque dans r (bytearray 4 Mio). Renvoie la fin de la zone libre."""
    ptrs = {}
    for pos, t in A.pointeurs(en):
        ptrs.setdefault(t, []).append(pos)
    pl = places(en)
    n_place = n_deplace = 0
    for ident, fr in trad.items():
        t = int(ident[1:], 16)
        orig = A.chaine(en, t)
        b, av = preparer(ident, fr, en, pl)
        avert.extend('%s : %s' % (ident, a) for a in av)
        if len(b) <= len(orig) + 1:
            r[t:t + len(orig) + 1] = b + b'\x00' * (len(orig) + 1 - len(b))
            n_place += 1
        elif ident.startswith('B'):
            # chaîne désignée par le code : `0B 24 00 0B lo hi` -> réécrire mot haut et mot bas
            refs = pushs(en).get(t, [])
            if not refs:
                raise Erreur('%s : aucune référence pushw' % ident)
            r[libre:libre + len(b)] = b
            cpu = libre - 0x200000 + 0x800000
            for pos in refs:
                if pos < 0:                                  # lda reg,(adr24)
                    p = -pos - 1
                    r[p + 1:p + 4] = cpu.to_bytes(3, 'little')
                    continue
                r[pos + 1:pos + 3] = (cpu >> 16).to_bytes(2, 'little')
                r[pos + 4:pos + 6] = (cpu & 0xFFFF).to_bytes(2, 'little')
            libre += len(b)
            n_deplace += 1
        else:
            if t not in ptrs:
                raise Erreur('%s : plus long que l\'anglais (%d > %d) et aucun pointeur connu'
                             % (ident, len(b) - 1, len(orig)))
            r[libre:libre + len(b)] = b
            cpu = libre - 0x200000 + 0x800000
            for pos in ptrs[t]:
                r[pos:pos + 4] = cpu.to_bytes(4, 'little')
            libre += len(b)
            n_deplace += 1
    return libre, n_place, n_deplace
