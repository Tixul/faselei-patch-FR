"""Fabrication de la ROM française de Faselei! et du patch IPS.

    python tools/build.py --rom ROM_EU.ngc --lang fr [--ips]
        -> out/fr.ngc (et out/fr.ips avec --ips : patch pour la ROM européenne)
    python tools/build.py ROM_EU SORTIE.ngc --trad FICHIER.tsv ...     (forme de travail)

- ROM d'entrée vérifiée : Faselei! (Europe), 2 Mio, CRC32 E705E30E une fois la zone des sauvegardes
  (0x1E0000-0x1FFFFF) remise à FF (un dump qui contient une partie sauvegardée est donc accepté).
  Avec --lang, la zone des sauvegardes de la sortie est vierge (FF).
- ROM de sortie : 4 Mio. Puce 1 = ROM d'origine (pointeur d'archive 0x24C566 modifié) ;
  puce 2 (fichier 0x200000 = CPU 0x800000) = archive des scènes RECONSTRUITE.
- Archive : en-tête (u16 0, u16 n, n x u32 décalages depuis la fin de la table), puis par scène :
  u16 0, u16 ta (début du texte), u16 tb (point d'entrée), code [0, ta), bloc texte.
  Le code n'est PAS modifié sauf les opérandes des instructions 19 (décalage dans le bloc texte).
  Les sauts/appels (1A/1B) visent le code : inchangés.
- Traductions : `lang/<code>/*.tsv` (TSV `id <TAB> texte`, `#` = commentaire), sauf les trois fichiers
  spéciaux `menus.tsv`, `champs.tsv`, `cadres.tsv`. Identifiants : SxxPyyyy = boîte de scène,
  Axxxxx = chaîne de la banque de texte (table de pointeurs), Bxxxxx = chaîne désignée par le code.
  Texte lisible : espace = espace, `$` ligne, `%#` fin de boîte, `|` boîte suivante, `/` ligne voulue,
  `¶` = séparateur 00 interne, `{XX}` octet brut. Le 00 final est ajouté par l'outil.
Détails : FORMAT.md.
"""
import struct
import sys
import zlib

import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vm  # noqa: E402
import police_fr  # noqa: E402

CRC_EN = 0xE705E30E          # ROM européenne, zone des sauvegardes vierge
SAUVEGARDES = (0x1E0000, 0x200000)   # flash des sauvegardes (« FAS1 ») : ignorée par le contrôle
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPECIAUX = ('menus.tsv', 'champs.tsv', 'cadres.tsv')
PTR_ARCHIVE = 0x4C566          # u32 = 0x254000 dans la ROM d'origine
PUCE2 = 0x200000
PUCE2_CPU = 0x800000

ACCENTS = police_fr.ACCENTS


class Erreur(Exception):
    pass


def encode(txt):
    out = bytearray()
    i = 0
    while i < len(txt):
        ch = txt[i]
        if ch == '{':
            j = txt.index('}', i)
            out.append(int(txt[i + 1:j], 16))
            i = j + 1
            continue
        if ch == ' ':
            out.append(0xB0)
        elif ch == '¶':
            out.append(0x00)
        elif ch in ACCENTS:
            out.append(ACCENTS[ch])
        elif 0x21 <= ord(ch) <= 0x7E:
            out.append(ord(ch) - 0x20)
        else:
            raise Erreur('caractère non codable %r dans %r' % (ch, txt))
        i += 1
    return bytes(out)


def lire_trad(chemins):
    t = {}
    for p in chemins:
        for n, l in enumerate(open(p, encoding='utf-8').read().splitlines()):
            if not l.strip() or l.startswith('#') or l.startswith('id\t'):
                continue
            c = l.split('\t')
            if len(c) < 2:
                raise Erreur('%s:%d : pas de tabulation' % (p, n + 1))
            t[c[0].strip()] = c[-1]
    return t


def fin_scene(d, s):
    """Fin de la scène. Dernière scène : fin de la dernière chaîne référencée (au-delà :
    17 444 octets de restes de l'archive, non référencés, laissés sur la puce 1)."""
    if s['fin'] is not None:
        return s['fin']
    ins, ok = vm.decode(d, s)
    txt = s['base'] + s['ta']
    refs = [struct.unpack('<H', ins[k][2])[0] for k in vm.refs_texte(ins)]
    return d.index(bytes(1), txt + max(refs)) + 1


def reconstruit(en, trad, avert=None):
    """Archive neuve. Traduction par BOÎTE (id SxxPyyyy de boites.py) : la 1re instruction
    de la boîte reçoit tout le texte français, les suivantes une chaîne vide."""
    import boites
    import texte_fr
    scenes = vm.entrees(en)
    blobs = []
    stats = dict(boites_trad=0)
    utilises = set()
    for s in scenes:
        ins, ok = vm.decode(en, s)
        assert ok
        txt = s['base'] + s['ta']
        fin = fin_scene(en, s)
        bloc = en[txt:fin]
        code = bytearray(en[s['entree']:txt])          # en-tête 6 octets + code
        ts, _ = boites.textes(en, s)
        if not ts:
            blobs.append(bytes(code) + bloc)
            continue
        cible = {}                                     # indice instruction -> octets (avec 00)
        for b, alerte in boites.grouper(ts, ins):
            ident = 'S%02dP%04X' % (s['n'], ts[b[0]][1])
            if ident not in trad:
                continue
            utilises.add(ident)
            fr = trad[ident]
            if ts[b[0]][4] != 0xA6:
                fr, av = texte_fr.mettre_en_forme(fr)
                if avert is not None:
                    avert.extend('%s : %s' % (ident, a) for a in av)
            cible[ts[b[0]][0]] = encode(fr) + b'\x00'
            for i in b[1:]:
                cible[ts[i][0]] = b'\x00'
            stats['boites_trad'] += 1
        # bloc neuf : chaînes d'origine (dédoublonnées) puis chaînes françaises
        neuf = bytearray()
        orig = {}
        vide = None
        for t in ts:
            k, p, r, b_, ap = t
            if k in cible:
                if cible[k] == b'\x00':
                    if vide is None:
                        vide = len(neuf)
                        neuf += b'\x00'
                    off = vide
                else:
                    off = len(neuf)
                    neuf += cible[k]
            else:
                if r not in orig:
                    orig[r] = len(neuf)
                    neuf += b_ + b'\x00'
                off = orig[r]
            struct.pack_into('<H', code, 6 + p + 1, off)
        if len(neuf) > 0xFFFF:
            raise Erreur('scène %d : bloc texte > 64 Kio' % s['n'])
        blobs.append(bytes(code) + bytes(neuf))
    inconnus = set(trad) - utilises
    if inconnus:
        raise Erreur('identifiants inconnus : %s' % ', '.join(sorted(inconnus)[:10]))
    n = len(blobs)
    arch = bytearray(struct.pack('<HH', 0, n))
    pos = 0
    for b in blobs:
        arch += struct.pack('<I', pos)
        pos += len(b)
    for b in blobs:
        arch += b
    return bytes(arch), stats


def cadres(r, chemin):
    """Agrandit des cadres : motif b0 02 x x b8 02 02 y y b8 04 02 l l b8 06 02 h h (trad/cadres.tsv)."""
    if not os.path.exists(chemin):
        return 0
    n = 0
    for l in open(chemin, encoding='utf-8').read().splitlines():
        if not l.strip() or l.startswith('#'):
            continue
        a, old, new = l.split('\t')
        if a.startswith('O'):                 # octet isolé (ex. position X d'un curseur)
            a = int(a[1:], 16)
            if r[a] != int(old):
                raise Erreur('octet %X : %s attendu, %d trouvé' % (a, old, r[a]))
            r[a] = int(new)
            n += 1
            continue
        if a.startswith('P'):                 # pushw immédiat isolé : 0B lo hi
            a = int(a[1:], 16)
            if r[a] != 0x0B or int.from_bytes(r[a + 1:a + 3], 'little') != int(old):
                raise Erreur('pushw %X : %s attendu' % (a, old))
            r[a + 1:a + 3] = int(new).to_bytes(2, 'little')
            n += 1
            continue
        a = int(a, 16)
        old = [int(v) for v in old.split(',')]
        new = [int(v) for v in new.split(',')]
        for k, off in enumerate((2, 7, 12, 17)):
            v = int.from_bytes(r[a + off:a + off + 2], 'little')
            if v != old[k]:
                raise Erreur('cadre %X : valeur %d trouvée, %d attendue' % (a, v, old[k]))
            r[a + off:a + off + 2] = new[k].to_bytes(2, 'little')
        n += 1
    return n


def vierge(en):
    """La ROM avec la zone des sauvegardes remise à FF."""
    a, b = SAUVEGARDES
    return en[:a] + bytes([0xFF]) * (b - a) + en[b:]


def verifier(en):
    if len(en) != 0x200000 or zlib.crc32(vierge(en)) != CRC_EN:
        raise Erreur('ROM attendue : Faselei! (Europe), 2 097 152 octets, CRC32 %08X '
                     '(zone des sauvegardes 0x1E0000-0x1FFFFF ignorée)' % CRC_EN)


def fabrique(en, trad, dossier=None):
    """dossier : fichiers menus/champs/cadres (défaut : trad/ du dossier de travail)."""
    verifier(en)
    if dossier is None:
        dossier = os.path.join(RACINE, 'trad')
        f_menus, f_champs, f_cadres = 'menus_fr.tsv', 'champs.tsv', 'cadres.tsv'
    else:
        f_menus, f_champs, f_cadres = SPECIAUX
    r = bytearray(en) + bytearray(b'\xff' * 0x200000)
    import banque
    police_fr.appliquer(r)
    avert = []
    scenes = {k: v for k, v in trad.items() if k.startswith('S')}
    hors = {k: v for k, v in trad.items() if k[0] in 'AB'}
    arch, stats = reconstruit(en, scenes, avert)
    stats['avertissements'] = avert
    r[PUCE2:PUCE2 + len(arch)] = arch
    struct.pack_into('<I', r, PTR_ARCHIVE, PUCE2_CPU)
    stats['archive'] = len(arch)
    libre = PUCE2 + len(arch) + 16
    libre, stats['banque_sur_place'], stats['banque_deplacees'] = banque.appliquer(r, en, hors, libre, avert)
    stats['cadres'] = cadres(r, os.path.join(dossier, f_cadres))
    import menus_fr
    chemin_menus = os.path.join(dossier, f_menus)
    libre, stats['menus'] = menus_fr.appliquer(r, en, chemin_menus, libre, avert)
    # champs à taille fixe (noms des fiches TS…) : trad/champs.tsv
    chemin_champs = os.path.join(dossier, f_champs)
    stats['champs'] = 0
    if os.path.exists(chemin_champs):
        for l in open(chemin_champs, encoding='utf-8').read().splitlines():
            if not l.strip() or l.startswith('#'):
                continue
            a, n, texte = l.split('\t')
            a, n = int(a, 16), int(n)
            b = banque.encode(texte)
            if len(b) + 1 > n:
                raise Erreur('champ %X : « %s » trop long (%d > %d)' % (a, texte, len(b) + 1, n))
            r[a:a + n] = b + bytes(n - len(b))
            stats['champs'] += 1
    import images_fr
    stats['images'] = images_fr.appliquer(r)
    import icones_fr
    stats['icones'] = icones_fr.appliquer(r)
    import titres_fr                       # titres de chapitre (images relogées sur la puce 2)
    libre, stats['titres'] = titres_fr.appliquer(r, libre)
    import intro_fr                        # légendes de l'intro animée (images, sur place)
    stats['intro'] = intro_fr.appliquer(r)
    stats['puce2_utilisee'] = hex(libre - PUCE2)
    return bytes(r), stats


def ecrire(chemin, octets):
    tmp = chemin + '.tmp'
    with open(tmp, 'wb') as f:
        f.write(octets)
    os.replace(tmp, chemin)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    if '--rom' in sys.argv:
        rom = sys.argv[sys.argv.index('--rom') + 1]
        code = sys.argv[sys.argv.index('--lang') + 1] if '--lang' in sys.argv else 'fr'
        dossier = os.path.join(RACINE, 'lang', code)
        chemins = sorted(os.path.join(dossier, f) for f in os.listdir(dossier)
                         if f.endswith('.tsv') and f not in SPECIAUX)
        en = vierge(open(rom, 'rb').read())
        rom_tr, stats = fabrique(en, lire_trad(chemins), dossier)
        os.makedirs(os.path.join(RACINE, 'out'), exist_ok=True)
        sortie = os.path.join(RACINE, 'out', code + '.ngc')
        ecrire(sortie, rom_tr)
        for a in stats.pop('avertissements'):
            print('  ⚠', a)
        print(sortie, stats)
        if '--ips' in sys.argv:
            import ips
            p = ips.fabrique(en, rom_tr)
            if ips.applique(en, p) != rom_tr:
                raise Erreur('le patch ne redonne pas la ROM traduite')
            ecrire(sortie[:-4] + '.ips', p)
            print(sortie[:-4] + '.ips : %d octets, vérifié' % len(p))
        return
    en = open(sys.argv[1], 'rb').read()
    sortie = sys.argv[2]
    chemins = []
    if '--trad' in sys.argv:
        i = sys.argv.index('--trad') + 1
        while i < len(sys.argv) and not sys.argv[i].startswith('--'):
            chemins.append(sys.argv[i])
            i += 1
    trad = lire_trad(chemins)
    rom, stats = fabrique(en, trad)
    ecrire(sortie, rom)
    for a in stats.pop('avertissements'):
        print('  ⚠', a)
    print(sortie, stats)


if __name__ == '__main__':
    main()
