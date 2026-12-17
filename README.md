# Faselei! — traduction française

**Faselei!** (Neo Geo Pocket Color, Sacnoth, 1999), entièrement en français : toutes les scènes et
dialogues, les briefings, les répliques de combat et la radio, les objets, TS, armes, pièces et puces, les
menus de la base, la boutique, le hangar, l'écran de programmation, l'aide, les titres de chapitre, le
prologue et l'intro animée.

<p align="center">
  <img src="screenshots/titre.png" alt="Écran titre" width="320">
  <img src="screenshots/dialogue.png" alt="Dialogue en français" width="320">
</p>

- **Partie 1 (français)** : jouer en français — le patch et comment l'appliquer.
- **Part 2 (English)** : the translation kit — tools and guide to translate the game into another language.

---

# Partie 1 — Jouer en français

## 1.1 Ce qu'il vous faut

Le patch : `patch/Faselei_FR_v1.0.1.ips`.

**Votre propre** copie de la cartouche **européenne**, non modifiée et sans en-tête. Aucune ROM n'est
fournie ici. Vérifiez-la :

| | ROM d'origine attendue |
|---|---|
| Nom (par exemple) | `Faselei! (Europe).ngc` |
| Taille | 2 097 152 octets |
| CRC32 | `E705E30E` |
| MD5 | `f580078164dc2b8dffb9f38eeec1035d` |
| SHA-1 | `48c04c8a261b25a942a9fe68abace8aad9deae23` |

Si votre fichier contient déjà une partie sauvegardée (certains émulateurs l'écrivent dans la ROM), ses
empreintes seront différentes : ce n'est pas grave, le patch fonctionne quand même et garde la sauvegarde.
Avec une autre ROM (japonaise, déjà modifiée, autre dump), le patch donnera un jeu cassé.

## 1.2 Méthode A — patch appliqué à la volée par l'émulateur

L'émulateur applique le patch en mémoire à chaque lancement : la ROM d'origine n'est **pas modifiée**.
Posez le fichier `.ips` à côté de la ROM, **sous le même nom**, puis lancez la ROM normalement :

```
Faselei! (Europe).ngc
Faselei! (Europe).ips
```

Ce patch **agrandit** la ROM (2 Mio → 4 Mio). En cas de souci avec l'application à la volée, utilisez
la méthode B.

## 1.3 Méthode B — créer une ROM française (console, ou tout autre émulateur)

Fabriquez une fois pour toutes une ROM patchée :

- avec un outil IPS courant : **Rom Patcher JS** (dans le navigateur), **Flips** ou **Lunar IPS** ;
  choisissez la ROM européenne, puis le `.ips`, et enregistrez le résultat ;
- ou avec l'outil fourni (Python 3) :

  ```
  python tools/ips.py apply "Faselei! (Europe).ngc" patch/Faselei_FR_v1.0.1.ips Faselei_FR.ngc
  ```

Depuis la ROM d'origine attendue, la ROM obtenue doit avoir ces empreintes, quel que soit l'outil :

| | ROM française obtenue |
|---|---|
| Taille | 4 194 304 octets |
| CRC32 | `1B5350B4` |
| SHA-1 | `2862fa863d02393c4705f9750fdc04b66ab995a2` |

## 1.4 Ce qui a été vérifié, ce qui ne l'a pas été (v1.0.1)

**Nouveau en v1.0.1** : correction du fichier de patch seulement, la traduction ne change pas. La v1.0 laissait à l'outil de patch le soin de remplir une partie de la zone ajoutée (2 Mio → 4 Mio) avec des zéros ; certains outils la remplissent avec des FF, ce qui abîmait le jeu (lettres ou textes manquants). Le patch écrit maintenant tout lui-même. La ROM française obtenue est identique à celle de la v1.0 (mêmes empreintes).

Vérifié à l'émulateur : intro animée, écran titre, création de partie (rang, nom, fabricant, nom de code),
prologue, scène d'ouverture, première mission et son tutoriel, combat (commandes, icônes, répliques,
barre PV/PA), base (QG, bazar, hangar, état, sauvegarde), boutique (rayons, fabricants, achat et vente),
titres de chapitre, briefing et début de mission du chapitre 8.

Tout le texte est contrôlé automatiquement (largeur et nombre de lignes de chaque boîte, place dans
chaque liste, codes du jeu) : la ROM n'est pas fabriquée s'il reste une erreur. Le mécanisme qui
reconstruit les scènes a été validé en le faisant tourner sans traduction : archive identique octet pour
octet, et jeu identique à l'original image par image.

Pas encore vu à l'écran : la plupart des scènes du milieu et de la fin du jeu (relues en texte, dans
l'ordre), la fin, le mode Duel par câble. Un retour est bienvenu si un texte déborde ou se coupe. La ROM
n'a pas encore été essayée sur une vraie console.

## 1.5 Choix de traduction

- Traduit depuis le **japonais** (le jeu est en kana), l'anglais de la version européenne servant
  seulement d'aide : il contient beaucoup de contresens, de phrases tronquées et de répliques sautées.
  On **adapte** plutôt qu'on ne traduit mot à mot : chaque réplique doit avoir du sens dite par ce
  personnage. Agnès vouvoie, l'équipage se tutoie, Hummer et Sanchan parlent avec gouaille.
- Quand la version anglaise avait changé un nom, le **japonais** est repris : **Doris** (et non Dorothy,
  y compris sous son portrait), l'**Orchidée**, **Elzam City** et **Metra City**, le **colonel** Brest, le
  plateau de **Golaon**… Les noms de TS restent ceux de la version européenne ; les plats sont japonais
  (ramen, gyoza, katsu…), comme dans l'original.
- **PV / PA** pour HP / AP ; les icônes de commandes de combat (2 lettres) ont été redessinées (Av, PG,
  PD, Re, A1…). Les noms d'engins affichés en combat tiennent en 6 lettres (« Orchi. », « Hélico »…).
- Police : minuscules accentuées ajoutées (é è ê ë à â ù û ô î ï ç œ et quelques capitales). Les menus de
  la base ont été élargis. Les titres de chapitre, le prologue et les légendes de l'intro (en anglais
  stylisé même dans la version japonaise) ont été redessinés en français.
- Laissés tels quels : le générique de fin (noms de l'équipe) et l'écran du mode Duel par câble.

## 1.6 Crédits

- **Traduction française, police, graphismes, outils** : **Tixul**, sous **licence MIT** (fichier
  `LICENSE`) pour les outils et les fichiers de traduction.
- *Faselei!* © 1999 Sacnoth. Ce projet de fans n'est ni affilié ni approuvé par les ayants droit. Il ne
  contient **ni ROM, ni BIOS, ni texte d'origine** : le patch ne contient que des octets modifiés, et les
  textes anglais et japonais ne sont obtenus qu'en les extrayant de ses propres ROM.

---

# Part 2 — Translation kit (English)

Everything needed to translate the game into **another Latin-alphabet language**. You edit text files;
the tools rebuild the ROM (scene archive rebuilt in a second 2 MiB chip, longer and extra boxes, accented
font, menu glyph sets, widened menus, redrawn images) and refuse to build while a rule is broken.

| Folder / file | Content |
|---|---|
| `lang/fr/` | the French translation (text files) and its style guide `CONSIGNES.md` — use it as your template |
| `tools/` | extract the text, check a translation, build the translated ROM and the IPS patch |
| `patch/` | the released French patch |
| `screenshots/` | the two screenshots shown at the top of this file |
| `FORMAT.md` | technical notes on the ROM: scenes, text codes, font, menus, images (in French) |

## 2.1 Requirements
- Python 3.9 or later (no other package needed to build; **Pillow** only for the preview images some
  tools can draw).
- The original **European ROM** (hashes in section 1.1): the game is rebuilt from it. The build checks
  it and refuses any other file (a save stored inside the file is ignored).
- The **Japanese ROM** (`Faselei! (Japan).ngc`, CRC32 `8F585838`) only to extract the Japanese text
  shown next to the English one.

## 2.2 Steps
1. **Extract the text** from *your own* ROMs (it is not distributed):
   ```
   python tools/lots.py       "Faselei! (Europe).ngc" "Faselei! (Japan).ngc"
   python tools/lots_ascii.py "Faselei! (Europe).ngc" "Faselei! (Japan).ngc"
   python tools/menus_cat.py  "Faselei! (Europe).ngc" "Faselei! (Japan).ngc" > out/menus_cat.txt
   ```
   This writes `out/lots/lot_01.tsv` … `lot_13.tsv` (scene boxes: `id · speaker · type · English ·
   Japanese`) and `out/lots/lot_A1.tsv` … `lot_A5.tsv` (other text: items, briefings, battle lines,
   shop…: `id · room (columns×lines) · English · Japanese candidates`), and the menu catalogue.
2. **Copy** `lang/fr` to `lang/<code>` (e.g. `lang/es`), rename `lot_NN_fr.tsv` to `lot_NN_<code>.tsv`,
   and translate (rules below).
3. **Check, then build** the ROM and the patch, and test in an emulator:
   ```
   python tools/controle.py --rom "Faselei! (Europe).ngc" lang/<code>/lot_*.tsv
   python tools/build.py --rom "Faselei! (Europe).ngc" --lang <code> --ips
   ```
   Output: `out/<code>.ngc` and `out/<code>.ips` (a patch for the **European** ROM, checked by
   re-applying it). ⚠️ Distribute the **.ips** only, never the ROM.

## 2.3 File formats and rules

Every `*.tsv` file in `lang/<code>/` is read (UTF-8, `#` starts a comment line), except the three special
files below. One line per text: `id<TAB>text`.

| id | Meaning |
|---|---|
| `SxxPyyyy` | a dialogue box of scene xx (lots 01-13) |
| `Axxxxx` | a string of the text bank (lots A), moved to the second chip when longer than the English |
| `Bxxxxx` | a string designated directly by the code (`lot_B1`, hand-made: shop reactions, Yes/No…) |

A text with no line keeps its English. Scene boxes (`S…`):
- write normal sentences: the tool wraps at **12 columns × 4 lines** by itself; `|` **new box** (add as
  many as you need), `/` forced new line;
- keep the game codes, anywhere in the sentence: `%N0` player's codename (counted 8), `%!` `%t1` at the
  start, `%w30` pause, `%$` money sign, and the **end codes** of the English (`%#`, `$`, `$$1` = question
  followed by a Yes/No choice: 3 lines max);
- `CHOIX` (choices): 12 characters, one line; the second option is at a fixed column (≤ 5 characters).

Other texts (`A…`, `B…`): the `room` column gives columns × lines; battle and radio lines keep their
2-character prefix (`A3`, `B0`…). Names in the combat top bar and shop lists: **6 characters**.

Special files: `menus.tsv` (menu glyph sets and index lists, see `tools/menus_fr.py` and
`out/menus_cat.txt`), `champs.tsv` (fixed-size name fields), `cadres.tsv` (widened menu frames and moved
cursors, old values checked).

Characters: `A-Z a-z 0-9`, `. , ; : ! ? - ' " ( ) + & %`, `…`, `« »` (shown as `"`), and
`é è ê ë à â ù û ô î ï ç É È Ê À Ç œ`, drawn on unused kana of the font (`ACCENTS` in
`tools/police_fr.py`: change them there for your language).

Language-specific graphics live in the tools (edit them for your language): `tools/titres_fr.py`
(chapter titles, hand-drawn italic font), `tools/intro_fr.py` (captions of the animated intro),
`tools/images_fr.py` (prologue, name under Doris's portrait, slot labels, HP/AP), `tools/icones_fr.py`
(2-letter battle command icons).

## 2.4 Credits and legal
- French translation, font, graphics and tools: **Tixul**, released under the **MIT License** (see
  `LICENSE`).
- *Faselei!* © 1999 Sacnoth. This fan project is not affiliated with or endorsed by the rights holders.
  It contains **no ROM, no BIOS and no original game text**; the English and Japanese text is only
  obtained by extracting it from your own ROMs.
