# Faselei! — notes techniques (ROM, scènes, texte, menus, images)

Tout ce qui suit a été mesuré sur la ROM européenne d'origine (2 Mio, CRC32 `E705E30E` zone des
sauvegardes vierge). Adresses **fichier** sauf mention ; la cartouche est vue en CPU 0x200000 (fichier 0 =
CPU 0x200000) ; la 2e puce de la ROM traduite (fichier 0x200000) est vue en CPU 0x800000.
La ROM japonaise utilise le même moteur et la même archive de scènes (ordre des scènes 29-32 décalé) ;
ses adresses diffèrent.

## Chaîne de construction
`tools/build.py` : ROM européenne (zone des sauvegardes 0x1E0000-0x1FFFFF remise à FF) → police
accentuée (`police_fr.py`) → archive des scènes reconstruite sur la puce 2 (`boites.py`, `texte_fr.py`)
→ texte de la banque (`banque.py`) → menus (`menus_fr.py`) → cadres élargis (`cadres.tsv`) → champs à
taille fixe (`champs.tsv`) → images (`images_fr.py`, `icones_fr.py`, `titres_fr.py`, `intro_fr.py`)
→ ROM de **4 Mio** → patch IPS **depuis la ROM européenne**, revérifié.
⚠ 0x1E0000-0x1FFFFF = flash des sauvegardes (« FAS1 ») : on n'y écrit jamais, tout le neuf va sur la puce 2.

## Scènes (1 955 boîtes)
- Archive en **0x54000** (seul pointeur : u32 en 0x24C566 = 0x254000) : u16 0, u16 n = 33, n × u32
  décalages (depuis la fin de la table). Scène : u16 0, u16 ta (début du bloc texte), u16 tb (point
  d'entrée), code [0, ta), bloc texte (chaînes terminées par 00).
- Machine virtuelle : interpréteur 0x204BA5, table 0x24C57E (`tools/vm.py`). Opérandes : 00-0A : 0 ·
  0B 0C : 1 · 0D 0E : 2 · 0F : 4 · 10-18 : 1 · **19 = u16 décalage dans le bloc texte** · 1A = u16 appel
  + 1 octet · 1B = u16 adresse de code · 1C-7F : 0 · 80-FF : 1 (appel natif). Le décodage linéaire
  retombe pile sur ta pour les 33 scènes.
- Texte = instruction `19` consommée par AA (afficher), A6 (choix) ou AB. Une boîte = instructions AA
  successives séparées seulement par `AA 01 03`.
- Reconstruction : le code n'est pas touché sauf les opérandes des `19` ; la 1re instruction d'une boîte
  reçoit tout le texte traduit, les suivantes une chaîne vide. Les sauts et appels (1A/1B) visent le
  code : inchangés. Sans traduction, l'archive est identique octet pour octet.
- Locuteur : `A3`(côté) parle, `9B`(côté, perso) portrait, `9C`(côté, expression) (`tools/locuteurs.py`).

## Codes du texte
ASCII − 0x20 (1 octet = 1 caractère), espace 0xB0. `$` (0x04) ligne, `$N` N lignes, `%#` attendre A et
vider (au milieu d'un texte : boîte ajoutée), `%!` page, `%t1` vitesse, `%N0` nom de code du joueur,
`%w30` pause, `%$` symbole monétaire, `@` = « … ».
Fenêtre de dialogue : **12 × 4**, coupure automatique à 12 (au milieu du mot), défilement au-delà.
⚠ ligne pleine (12) + `$` = ligne vide ; `$` suivi d'un chiffre = code « N lignes » (un nombre ne doit
jamais commencer une ligne : `texte_fr.py` le colle au mot précédent) ; une espace de bourrage seule en
fin de ligne n'est pas affichée.
Japonais : kana 0x60-0xFF et `FF xx`, pas de kanji (tables dans `tools/fas.py`).

## Police
8 × 8, 1 bit/pixel, fichier **0x110466** + 8 × code (pointeur RAM 0x454E). Une seule police pour le
texte. Les kana (0x60-0xFF) sont présents mais inutilisés dans la ROM européenne : les accents sont
dessinés en 0x80-0x91 (`police_fr.py`).

## Texte de la banque (0x4B000-0x54000)
Objets, TS, armes, pièces, plats, descriptions (12 × 4), briefings, lieux, répliques de combat et radio
(préfixe lettre + chiffre), boutique. Chaînes ASCII terminées par 00, citées par des pointeurs u32
(`tools/ascii_txt.py`) ; plus longue que l'anglais : copiée sur la puce 2 et **tous** ses pointeurs
réécrits. Chaînes désignées par le code (lot B) : motif `0B 24 00 0B lo hi` (pushw mot haut 0x0024 ou
0x0025, puis mot bas) ou `lda reg,(adr24)` (`F2 lo mid 24 3r`) : les opérandes sont réécrits.
Encodage de cette banque (convertisseur 0x203C9C) : `{` passe en katakana ; les accents (posés sur des
katakana) s'écrivent `{` + (code + 0x40) + `}` (`banque.encode`).
Table des engins 0x4BE3C (pas 0x1C, nom sur 16 octets) : nom en combat = **6 caractères** (le 7e écrase
« PV »).

## Menus = jeu de glyphes + listes d'indices
Chaque écran charge une chaîne de lettres UNIQUES (lecteur 0x203CB3, tampon RAM 0x6B8B, dessinées dans
des tuiles), puis ses entrées sont des listes d'indices dans ce jeu, terminées par FF (ex. menu de la
base : listes en 0x4D152…, pointeurs u32 en 0x4D180). La VF reconstruit chaque jeu de glyphes (capacité
= argument du chargeur) et réencode toutes ses listes (`menus_fr.py`, `lang/fr/menus.tsv` :
`L<liste>` = liste, `J<jeu>` = texte chargé tel quel, `X<jeu>` = jeu exclusif, `P<jeu>` = glyphe imposé).
Cadres : descripteurs « `b0 02 x b8 02 02 y b8 04 02 l b8 06 02 h` », cadres dessinés par
`pushw 5,h,l,y,x,1`, curseurs en dur (`ld (XBC+0x40),n`, `ld (0x453A),n`) : `cadres.tsv`.
Choix (A6) : la 2e option est à colonne fixe (~7) → options de 5 caractères au plus.

## Images
Tuiles 2 bits/pixel brutes : 8 lignes de u16 petit-boutiste, pixel x = bits (14 − 2x, 15 − 2x).
- **Prologue** (« 2095 Londres… ») : 5 écrans, carte 20 × 19 mots (tuile − 0x20) en BASE, tuiles en
  BASE + 760 ; lettres = police du jeu en négatif, une tuile par case (`images_fr.prologue`).
- **Intro animée** : même format (0x2000 = case vide, bits 9-12 palette) ; légendes en police fine
  (encre 3) : 0x1C0FC3, 0x1C2009, 0x1C53B9, et la carte superposée 0x1C6581 qui utilise les tuiles de
  l'image 0x1C6879. Le français réutilise les tuiles des anciennes cases de texte (`intro_fr.py`).
  0x1C4299 environ contient aussi une légende (« Let's go to the bazaar!! ») jamais vue à l'écran.
- **Titres de chapitre** : ressources 0x10 et 0x13 du paquet 3 de l'archive de ressources (pointeur RAM
  0x4B10 = 0x284000 ; paquet k : base = A + 4 + 4n + u32[A + 4 + 4k] ; ressource i : u32 en P + 4 + 4i,
  relatif à P + 4 + 4m). Image : en-tête 14 octets (octets 4-5 = largeur 0x14 et hauteur, 6-7 = nombre
  de tuiles, 8-13 = palettes), carte 20 × h mots, tuiles chargées en VRAM 0x90. Un chapitre = bloc de
  48 px (rangées 0-2 « Chap. N », 3-5 le titre). Images recomposées et **relogées** sur la puce 2
  (entrées 0x107E12 / 0x107E1E réécrites) : `titres_fr.py`. Appel natif 0x231F9E ; chapitre < 8 →
  ressource 0x10, sinon 0x13.
- **Icônes de commandes** : planche 0x10E706 (18 × 9, carte 0x10E73E, 100 tuiles en 0x10E882, VRAM 0x90+),
  table commande → case 0x4FAD8 ; tuiles dédoublonnées entre icônes → recomposées (`icones_fr.py`).
- Nom sous le portrait de Doris, étiquettes des emplacements (bloc 0x10E0F6 + 16 t), « HP. » du combat
  (0x110EEE/0x110EFE) et cadre « AP » : `images_fr.py`.

## Progression (pour tester)
RAM 0x4FD6 = chapitre − 1 : écrite à la base, le QG donne le briefing de ce chapitre puis le départ en
mission (titre du chapitre). Scènes de chapitre : 7 (chap. 1), 9, 11, 13, 15, 17, 19, 21, 23, 25, 27,
29, 30 (chap. 13). A + B + OPTION tenus une seconde = redémarrage (0x201B2C → 0x200097), sans effet
sur la sauvegarde.
