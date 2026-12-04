import sys, json, os
sys.path.insert(0, '/tmp/claude-0/s/807254263493/scratchpad/tools')
import ads

OUT = '/tmp/claude-0/s/807254263493/scratchpad/out/'
NATURE = {
    'G1': 'image générée (Kontext + agrandissement IA), fixe avec zoom lent',
    'G2': 'image générée (Kontext + agrandissement IA), fixe avec zoom lent',
    'G10': 'image générée (Kontext + agrandissement IA), fixe avec zoom lent',
    'G12': 'image générée (Kontext + agrandissement IA), fond du carton final',
    'G6b': 'image générée G6 retouchée (plafonnier blanc, lampe éteinte), fixe avec zoom lent',
    'G8': 'image générée G8 (avant), fixe avec zoom lent',
    'G3': 'image générée animée (Seedance, vagues seulement)', 'G4': 'image générée animée (Seedance, vagues seulement)',
    'G5': 'image générée animée (Seedance, vagues seulement)', 'G6': 'image générée animée (Seedance, vagues seulement)',
    'G7': 'image générée animée (Seedance, vagues seulement)', 'G9': 'image générée animée (Seedance, vagues seulement)',
    'G11': 'image générée animée (Seedance, vagues seulement)',
    'R1c_b': 'clip réel R1c (20,1 à 21,5 s), agrandi par IA, marque du socle effacée',
    'R1c_d': 'clip réel R1c (18,7 à 20,0 s), agrandi par IA',
}
BRIEF = {
    '01': 'G1 | G9 | G9 resserré', '02': 'R1c | G4 | R2b | G10', '03': 'G4, G5, R2a, R1b, G6, R3',
    '04': 'R1a | G9 | G3', '05': 'R1a | G6 | R1c', '06': 'G2 | G9 large puis resserré | G11',
    '07': 'G6 retouché | G6 | R1c | photo dans la main | R2a', '08': 'R1a | G3 puis G11 | G6',
    '09': 'R1a | G3 | G6', '10': 'G7 | G8 | G7 puis G4'}
SUBST = {
    '01': 'Aucun remplacement.',
    '02': 'R2b (télécommande, inscription « Havie » lisible) remplacé par G3.',
    '03': 'R2a (tableau à l\'épaule nue) remplacé par G7 ; R1b (chambre rouge) remplacé par G3 ; R3 (bureau : lampe à côté d\'un écran et d\'un ordinateur, limite 4) remplacé par G9.',
    '04': 'R1a (inscription « Havie » à 0,6 s, tableau à l\'épaule nue à 2,25 s) remplacé par G1.',
    '05': 'R1a remplacé par G2.',
    '06': 'Aucun remplacement.',
    '07': 'Photo dans la main (inscription « Havie ») remplacée par G1 ; R2a remplacé par G7.',
    '08': 'R1a remplacé par G1.',
    '09': 'R1a remplacé par G2.',
    '10': 'Aucun remplacement.'}
SOUND = {'white': 'bruit blanc de la boutique', 'pink': 'bruit rose de la boutique', 'brown': 'bruit brun de la boutique',
         'water': 'eau douce (ElevenLabs, raie à 199 Hz filtrée)', 'rain': 'pluie douce (ElevenLabs, raie à 199 Hz filtrée)'}


def fiche(k):
    ad = ads.ADS[k]
    n = k.split('_')[0]
    t = 0.0
    lines = [f"### Nelyvo_{k}.mp4 ({ad['dur']} s)", '']
    lines.append('Textes : ' + ' / '.join(f"« {e[0]} » ({e[1]:g}–{e[2]:g} s)" for e in ad['texts']))
    lines.append('')
    lines.append(f"Plan du brief : {BRIEF[n]}. Remplacements : {SUBST[n]}")
    lines.append('')
    lines.append('| Temps | Source | Nature |')
    lines.append('|---|---|---|')
    for s in ad['shots']:
        lines.append(f"| {t:.2f}–{t + s['dur']:.2f} s | {s['src'].replace('R1c_b', 'R1c').replace('R1c_d', 'R1c')} | {NATURE[s['src']]} |")
        t += s['dur']
    lines.append(f"| {t:.2f}–{ad['dur']:.2f} s | G12 + logo | carton final |")
    lines.append('')
    gen = sorted({s['src'] for s in ad['shots'] if s['src'].startswith('G')} | {'G12'}, key=lambda x: int(x[1:].replace('b', '')))
    real = sorted({s['src'].replace('_b', '').replace('_d', '') for s in ad['shots'] if s['src'].startswith('R')})
    lines.append('Images générées : ' + ', '.join(gen) + '.')
    lines.append('Clips réels : ' + (', '.join(real) + ' (retouchés)' if real else 'aucun') + '. Photos : aucune. Logo : nelyvo_logo_brun_fonce_transparent_1.png (recolorié crème).')
    snd = [SOUND[a['name']] for a in ad['audio'] if a['kind'] == 'bed']
    clk = [f"{a['t']:g} s" for a in ad['audio'] if a['kind'] == 'click']
    lines.append('Son : ' + ' + '.join(snd) + (f' ; clic d\'interrupteur (ElevenLabs) à {", ".join(clk)}' if clk else '') + '. Aucune musique, pas de voix off.')
    lines.append('')
    return '\n'.join(lines)


SCORES = {  # première seconde, lisibilité, fidélité produit, réalisme, limites
    '01': (9, 9, 8, 8, 10), '02': (8, 9, 7, 8, 10), '03': (8, 9, 8, 8, 10), '04': (9, 9, 8, 8, 10), '05': (9, 9, 7, 8, 10),
    '06': (9, 9, 8, 8, 10), '07': (8, 9, 7, 8, 10), '08': (9, 9, 8, 8, 10), '09': (9, 9, 8, 8, 10), '10': (8, 9, 8, 8, 10)}

HEADER = '''# Nelyvo : 18 vidéos (10 pubs + variantes B/C), sources, images générées et contrôle qualité

Format de tous les fichiers : 1080 × 1920, 30 images par seconde, MP4 H.264 (yuv420p, BT.709), son AAC 48 kHz stéréo. Aucune musique, pas de voix off.
Le carton final (logo, « Lumière aurore + bruit blanc + enceinte », « 69,90 €, livraison offerte ») occupe les 1,5 dernières secondes de chaque durée. Textes en Inter Bold, blanc avec ombre douce, 3 lignes maximum, entièrement dans la zone sûre (hors 14 % du haut, 35 % du bas et 6 % de chaque côté).

## Ce que j'ai remplacé, et pourquoi (limites 1 et 6 et limite 4 du brief)
- **R1a** (inscription « Havie » sur le socle à 0,6 s, tableau à l'épaule nue à 2,25 s) : remplacé par G1 (04, 08) ou G2 (05, 09).
- **R2a** (tableau à l'épaule nue) : remplacé par G7. **R1b** (chambre rouge) : remplacé par G3. **R2b** (télécommande, « Havie » lisible) : remplacé par G3.
- **Photo dans la main** (home_1, « Havie » sur le socle) : remplacée par G1 en 07.
- **R3** (bureau) : **non utilisé**. La lampe y est posée à côté d'un écran et d'un ordinateur portable (limite 4 : « près d'un appareil électrique »), avec une deuxième lampe et un logo tiers. Remplacé par G9 en 03. Si tu veux R3 malgré tout, dis-le-moi.
- **R1c** : gardé, mais uniquement 18,7 à 21,5 s, recadré à droite du tableau qui est à gauche de l'image, agrandi par IA, et une petite marque sur le socle de la lampe est effacée par retouche (la lampe n'a plus aucune inscription).
- Les plans sont **recalés** parce que le carton final de 1,5 s mange la fin de chaque durée (chaque plan reste entre 1,5 et 3 s).
- Le logo brun foncé est **recolorié en crème** : brun sur fond ambre était illisible.
- G1, G2, G10 et G12 restent des images fixes avec zoom lent : leur animation IA rendait la lumière plus spectaculaire que sur R1 et R2. G3, G4, G5, G6, G7, G9 et G11 sont animées par IA (vagues seulement).

## À savoir avant de diffuser
1. **La lampe de R1c n'a pas le même aspect que celle de la photo de référence** (verre à motif et socle sombre, contre un dôme laiteux sur socle bois). Dans 02, 05 et 07, les deux apparaissent dans la même vidéo. Je note la fidélité à 7 sur ces trois vidéos, et je ne peux pas la relever sans quitter ton plan : dis-moi si tu veux les versions sans R1c.
2. Les clips R1c montrent une enseigne « HOME » accrochée au mur (objet réel du décor, pas du texte incrusté). Je peux la masquer par un recadrage plus serré, au prix d'un plan encore plus flou.
3. **Droits** : ton document dit « à confirmer auprès de Carole ». Rien n'est publié.
4. La première image est la plus lumineuse de chaque vidéo à 1 à 3 % près : le zoom du premier plan éclaircit légèrement ses propres images suivantes (03 : 3 %).
5. Niveau sonore : tous les fichiers sont autour de −23 LUFS, pic max −1,3 dBFS. Aucune raie tonale persistante détectée (eau et pluie générées avaient une raie à 199 Hz, filtrée).

## Notes de contrôle qualité (/10)
Chaque vidéo a été regardée image par image sur planche (une image toutes les 0,5 s) et par un balayage automatique de chaque transition (aucun saut ni flash hors des coupes prévues). Aucune limite du brief n'est enfreinte (nudité, musique, promesse santé, lampe près de l'eau ou d'un appareil, faux avis ou fausse promo, filigrane, texte incrusté, logo Havie ou Medhavie).

| Vidéos | 1re seconde | Lisibilité | Fidélité produit | Réalisme | Limites |
|---|---|---|---|---|---|
''' + '\n'.join(f"| {k} | {v[0]} | {v[1]} | {v[2]}{' (voir point 1)' if v[2] < 8 else ''} | {v[3]} | {v[4]} |" for k, v in SCORES.items()) + '''

Détail : 01 = A, B, C ; 02 = A, B, C ; 03 = A, B, C ; 08 = A, B, C ; les autres n'ont que la version A. Les variantes B et C ne changent que le texte d'accroche.

'''

if __name__ == '__main__':
    out = [HEADER, '## Fiche de chaque fichier', '']
    for k in ads.ORDER:
        out.append(fiche(k))
    open(OUT + 'FICHES_VIDEOS.md', 'w').write('\n'.join(out))
    print('ok')
