"""The 18 Nelyvo ads (10 ads + B/C hook variants). Durations include the 1.5 s end card (G12 + logo + texts)."""
from build import seg

NB = ' '


def A(id_, dur, shots, texts, audio, **kw):
    d = dict(id=id_, dur=dur, shots=shots, texts=texts, audio=audio)
    d.update(kw)
    return d


# audio helpers ---------------------------------------------------------
def bed(name, rms, start=0.0, end=None):
    d = dict(kind='bed', name=name, rms=rms, start=start)
    if end is not None:
        d['end'] = end
    return d


def click(t, gain=0):
    return dict(kind='click', t=t, gain=gain)


ADS = {}

# ---------------------------------------------------------------- 01 (12 s)
shots01 = [
    seg('G1', 3.0, z=(1.0, 1.10)),
    seg('G9', 2.0, t0=0.0, z=(1.0, 1.04)),
    seg('G9', 2.0, t0=2.0, z=(1.15, 1.25), follow=(0.47, 0.55)),
    seg('G9', 1.75, t0=6.5, z=(1.0, 1.08), follow=(0.5, 0.54)),
    seg('G9', 1.75, t0=8.0, z=(1.08, 1.18), follow=(0.5, 0.54)),
]
aud01 = [bed('water', -24.0), bed('white', -27.0)]
for v, txt in (('A', "À la personne qui a eu l'idée de la douche en lumière tamisée : merci."),
               ('B', "Plafonnier éteint. Salle de bain transformée."),
               ('C', "Ma douche du soir, version aurore.")):
    ADS[f'01_{v}'] = A(f'01_{v}', 12, shots01, [(txt, 0.0, 10.5)], aud01)

# ---------------------------------------------------------------- 02 (14 s)
shots02 = [
    seg('R1c_b', 3.0, speed=0.4667, z=(1.22, 1.38), c=(0.5, 0.80)),
    seg('G4', 2.0, t0=0.0, z=(1.0, 1.05)),
    seg('G4', 2.0, t0=2.0, z=(1.25, 1.35), follow=(0.5, 0.55)),
    seg('G3', 1.5, t0=0.0, z=(1.0, 1.05)),
    seg('G3', 1.5, t0=1.5, z=(1.2, 1.3), follow=(0.5, 0.55)),
    seg('G10', 2.5, z=(1.0, 1.12)),
]
aud02 = [bed('brown', -19.0)]
for v, hook in (('A', "Pourquoi il te faut une Nelyvo"), ('B', "3 raisons de laisser le plafonnier éteint"),
                ('C', "Une lampe, trois usages")):
    ADS[f'02_{v}'] = A(f'02_{v}', 14, shots02,
                       [(hook, 0.0, 3.0), ("1. Fini le plafonnier", 3.0, 7.0),
                        ("2. Bruit blanc intégré", 7.0, 10.0), ("3. Enceinte Bluetooth", 10.0, 12.5)], aud02)

# ---------------------------------------------------------------- 03 (11 s)
shots03 = [
    seg('G4', 2.0, t0=0.0, z=(1.0, 1.05)),
    seg('G5', 1.5, t0=0.0, z=(1.0, 1.02)),
    seg('G7', 1.5, t0=2.5, z=(1.15, 1.22), follow=(0.5, 0.55)),
    seg('G3', 1.5, t0=0.8, z=(1.1, 1.18), follow=(0.5, 0.55)),
    seg('G6', 1.5, t0=0.0, z=(1.0, 1.03)),
    seg('G9', 1.5, t0=2.0, z=(1.0, 1.05)),
]
aud03 = [bed('pink', -21.0)]
for v, txt in (('A', "La lumière la plus cosy que tu allumeras ce soir"), ('B', "Chez moi après 20 h"),
               ('C', "Une seule lampe a changé toute la pièce")):
    ADS[f'03_{v}'] = A(f'03_{v}', 11, shots03, [(txt, 0.0, 9.5)], aud03)

# ---------------------------------------------------------------- 04 (7 s)
shots04 = [
    seg('G1', 1.8, z=(1.0, 1.06)),
    seg('G9', 1.9, t0=0.5, z=(1.0, 1.05)),
    seg('G3', 1.8, t0=0.0, z=(1.0, 1.06)),
]
ADS['04_A'] = A('04_A', 7, shots04,
                [("J'éteins tout.", 0.0, 1.8),
                 ("J'éteins tout. J'allume ça.", 1.8, 5.5, ["J'éteins tout.", "J'allume ça."])],
                [bed('water', -21.0), click(0.35)])

# ---------------------------------------------------------------- 05 (7 s)
shots05 = [
    seg('G2', 1.8, z=(1.0, 1.06)),
    seg('G6', 1.9, t0=0.0, z=(1.0, 1.04)),
    seg('R1c_b', 1.8, speed=0.7778, z=(1.0, 1.0), expo=0.85),
]
ADS['05_A'] = A('05_A', 7, shots05,
                [("C'est juste une lampe…", 0.0, 3.7), ("… enfin, non.", 3.7, 5.5)],
                [bed('white', -22.0, start=3.7)])

# ---------------------------------------------------------------- 06 (11 s)
shots06 = [
    seg('G2', 2.0, z=(1.0, 1.07)),
    seg('G9', 2.8, t0=0.0, z=(1.0, 1.04)),
    seg('G9', 2.4, t0=6.5, z=(1.0, 1.10), follow=(0.5, 0.54)),
    seg('G11', 2.3, t0=0.0, z=(1.0, 1.08)),
]
ADS['06_A'] = A('06_A', 11, shots06, [("Il me faut cette lumière dans ma salle de bain", 0.0, 9.5)],
                [bed('rain', -21.0)])

# ---------------------------------------------------------------- 07 (17 s)
shots07 = [
    seg('G6b', 1.75, z=(1.0, 1.05)),
    seg('G6b', 1.75, z=(1.2, 1.28), follow=(0.5, 0.52)),
    seg('G6', 1.75, t0=0.0, z=(1.0, 1.04)),
    seg('G6', 1.75, t0=1.75, z=(1.18, 1.26), follow=(0.5, 0.52)),
    seg('R1c_d', 1.5, speed=0.9067, z=(1.0, 1.0)),
    seg('R1c_b', 1.5, speed=0.9333, z=(1.0, 1.0)),
    seg('G1', 1.75, z=(1.0, 1.06)),
    seg('G1', 1.75, z=(1.35, 1.45), follow=(0.5, 0.55)),
    seg('G7', 2.0, t0=3.0, z=(1.0, 1.08)),
]
ADS['07_A'] = A('07_A', 17, shots07, [("Ta chambre ne sera plus jamais la même", 0.0, 15.5)], [bed('brown', -19.0)])

# ---------------------------------------------------------------- 08 (9 s)
shots08 = [
    seg('G1', 2.0, z=(1.0, 1.08)),
    seg('G3', 2.0, t0=0.0, z=(1.0, 1.06)),
    seg('G11', 1.5, t0=0.0, z=(1.0, 1.06)),
    seg('G6', 2.0, t0=1.0, z=(1.0, 1.05)),
]
aud08 = [bed('white', -23.0)]
for v, txt, lo in (('A', "Ne montre pas cette lampe à ta copine. Tu ne la reverras plus.",
                    ["Ne montre pas cette", "lampe à ta copine.", "Tu ne la reverras plus."]),
                   ('B', "Ne montre pas cette lampe à ton copain. Tu ne la reverras plus.",
                    ["Ne montre pas cette", "lampe à ton copain.", "Tu ne la reverras plus."]),
                   ('C', "La lampe qu'on va te piquer", None)):
    ADS[f'08_{v}'] = A(f'08_{v}', 9, shots08, [(txt, 0.0, 7.5, lo) if lo else (txt, 0.0, 7.5)], aud08)

# ---------------------------------------------------------------- 09 (8 s)
shots09 = [
    seg('G2', 1.5, z=(1.0, 1.06)),
    seg('G3', 1.5, t0=0.0, z=(1.0, 1.05)),
    seg('G3', 1.5, t0=1.5, z=(1.2, 1.28), follow=(0.5, 0.55)),
    seg('G6', 2.0, t0=0.5, z=(1.0, 1.05)),
]
ADS['09_A'] = A('09_A', 8, shots09, [("Si tout le monde savait ce que change une lumière tamisée le soir…", 0.0, 6.5)],
                [bed('water', -21.0)])

# ---------------------------------------------------------------- 10 (16 s)
shots10 = [
    seg('G7', 2.25, t0=0.0, z=(1.0, 1.04), expo=1.10),
    seg('G7', 2.25, t0=2.25, z=(1.15, 1.22), follow=(0.5, 0.55), expo=1.10),
    seg('G8', 2.25, z=(1.0, 1.05)),
    seg('G8', 2.25, z=(1.18, 1.26), follow=(0.5, 0.55)),
    seg('G7', 1.5, t0=5.0, z=(1.0, 1.05), expo=1.10),
    seg('G7', 1.5, t0=6.5, z=(1.2, 1.28), follow=(0.5, 0.55), expo=1.10),
    seg('G4', 2.5, t0=0.5, z=(1.0, 1.08)),
]
ADS['10_A'] = A('10_A', 16, shots10,
                [("Ton appart va très bien. C'est l'éclairage le problème.", 0.0, 4.5,
                  ["Ton appart va très bien.", "C'est l'éclairage", "le problème."]),
                 ("Plafonnier blanc = salle d'attente.", 4.5, 9.0),
                 ("Tu veux du cosy ? Voilà.", 9.0, 14.5)],
                [bed('pink', -22.0), click(4.5), click(9.0)])

ORDER = ['01_A', '01_B', '01_C', '02_A', '02_B', '02_C', '03_A', '03_B', '03_C', '04_A', '05_A', '06_A', '07_A',
         '08_A', '08_B', '08_C', '09_A', '10_A']


BOOST = {'01': 1.21, '02': 1.0, '03': 1.31, '04': 1.22, '05': 1.16, '06': 1.16, '07': 1.0, '08': 1.27, '09': 1.30, '10': 1.0}
AGAIN = {'01': -2.4, '02': 1.9, '03': 1.7, '04': -4.6, '05': 0.4, '06': -5.6, '07': 1.9, '08': 1.3, '09': -4.6, '10': 2.6}
for _k, _ad in ADS.items():
    _ad['boost'] = BOOST[_k.split('_')[0]]
    _ad['again'] = AGAIN[_k.split('_')[0]]
