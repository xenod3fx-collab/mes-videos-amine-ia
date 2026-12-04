# Étape 1 : visuels G1 à G12 (lampe Nelyvo)

Date : 04/12/2026. Planche : `planche_G1-G12.jpg`. Visuels retenus : dossier `visuels/`.

## Source unique de toutes les images
Photo de référence jointe à chaque génération : `lumivia_g_hero.jpg` (boutique Nelyvo, 2048 × 2048, socle bois sans inscription).
Aucune image des vidéos modèles 01 à 10 n'est utilisée (le dossier Drive qui devait les contenir est vide).
Les photos `nelyvo_home_1/2/3.jpg` et les clips R1, R2, R3 n'ont **pas** servi à générer ces images (voir « Contrôle des sources » plus bas).

## Modèles utilisés (Replicate)
- `black-forest-labs/flux-kontext-pro` : lampe la plus fidèle à la photo, mais sort en gros plan et en 752 × 1392.
- `google/nano-banana-pro` : plans larges, vagues de lumière réalistes, 1536 × 2752, mais dôme un peu plus blanc et socle un peu plus court.
- Règle : 4 essais par scène (2 de chaque modèle), plus des reprises quand les 4 premiers étaient rejetés.

## Prompt envoyé (blocs de ta consigne conservés mot pour mot)
`PRÉAMBULE technique` + `SCENE: <texte Gx>` + `EXTRA` + `STYLE` + `NEGATIVE`.
- PRÉAMBULE (ajouté par moi, pour qu'un modèle d'édition sache se servir de la photo) : « The reference image shows the product: a lamp with a smooth milky frosted dome on a plain wood-grain base, no engraved text, no buttons. Reproduce this exact lamp. Create a NEW photograph of the scene below; do not copy the reference photo's hand, arm or background unless the scene asks for a hand. »
- EXTRA (ajouté par moi) : « Light behaviour: the ripples are flowing, flame-like, water-caustic streaks of warm amber light, soft and natural, no stronger and no more spectacular than in a real phone photo of this lamp. The lamp dome glows soft warm cream-yellow. No framed pictures, posters or paintings on any wall. No hands or arms unless the scene asks for one. »
- Pour les reprises de G6 et G7 : « The lamp is wireless and cordless: absolutely no cable, no cord, no plug, no power strip and no wall socket anywhere in the frame. »
- G2 : j'ai explicité « same composition » en « woman's hand with a slim wrist … soft grey long knitted sleeve ».
- G8 et G11 : retouches avec leur propre consigne (voir `prompts/`).

## Images retenues
| Visuel | Fichier | Modèle | Essai | Écartés et pourquoi |
|---|---|---|---|---|
| G1 | G1_main_homme.jpg | Kontext, graine 202 | 2/4 | NBP ×2 : câble visible, main à plat ; Kontext 101 : main moins naturelle |
| G2 | G2_main_femme.jpg | Kontext, graine 202 | 2/4 | NBP ×2 : câble visible (#4), main à plat ; Kontext 101 : torse visible, motifs en cœur |
| G3 | G3_chevet_livre.jpg | Kontext, graine 101 | 1/4 | NBP ×2 : lampe moins fidèle, table rustique ; Kontext 202 : cadre de tableau en haut |
| G4 | G4_salon_table_basse.jpg | NBP | 1/4 | Kontext ×2 : gros plan, pas de salon ; NBP #2 : lampe plus blanche, tringle |
| G5 | G5_table_deux_mugs.jpg | NBP | 2/4 | Kontext ×2 : gros plan (#2 : prise et câble noir) ; NBP #1 : fil de la lampe sur la table |
| G6 | G6_chambre_large.jpg | NBP | reprise 3 (7 essais) | Kontext ×2 : pas de vue large ; NBP original ×2 : câble blanc jusqu'à la prise ; reprises 1 et 2 : fil et prise branchée |
| G7 | G7_salon_apres.jpg | NBP | reprise 1 (8 essais) | Kontext ×2 : gros plan ; NBP #1 : fil vers un boîtier ; #2 : lampe lointaine ; reprise 2 : bande dupliquée ; 3 : prise et 2e source de lumière ; 4 : fil derrière le pied |
| G8 | G8_salon_avant.jpg | NBP, retouche de G7 | 3/4 | Kontext ×6 : la lampe reste allumée ; essais sur l'ancien G7 : câble |
| G9 | G9_salle_de_bain_etagere.jpg | NBP | 1/4 | Kontext #2 : câble noir ; Kontext #1 : étagère non « haute » ; NBP #2 : pieds sous le socle |
| G10 | G10_telephone_ecran_noir.jpg | Kontext, graine 101 | 1/4 | Kontext 202 : deux mains ; NBP ×2 : écran gris reflétant, pas noir |
| G11 | G11_chevet_bleu_vert.jpg | Kontext, retouche de G3 | 1/4 | 4 essais valides, le #1 est le plus doux |
| G12 | G12_carton_final_fond.jpg | Kontext, graine 101 | 1/4 | Kontext 202 : câble blanc ; NBP #1 : vagues chargées et câble possible ; NBP #2 : image cassée en 3 panneaux |

NBP = nano-banana-pro.

## Contrôle qualité des 12 visuels
Vérifié à l'œil, en pleine résolution autour de la lampe : aucun visage, aucune peau nue autre que des mains, aucun câble ni prise, aucun texte ou logo, aucun bouton ajouté, aucune eau, aucune douche ou baignoire, aucun tableau. G9 : étagère sèche, pièce sans évier ni douche visibles, lampe loin de toute eau.

## Points à connaître avant de valider
1. **Fidélité de la lampe** : G1, G2, G3, G10, G11, G12 (Kontext) sont quasi identiques à ta photo. Sur les plans larges (G4 à G9), le dôme est un peu plus blanc et le socle un peu plus court. La forme reste celle d'un dôme sur socle bois, sans bouton ni inscription.
2. **Lumière** : sur G1, G2, G3, G10, G12 les vagues sont des arcs doux, plus sages que sur R1 et R2. Sur G4 à G9 elles sont réalistes (traînées verticales) et couvrent murs et plafond.
3. **Résolution** : les visuels Kontext font 752 × 1392. Il faudra les agrandir d'environ 1,45 fois pour 1080 × 1920 (je propose un agrandisseur IA à l'étape 2).
4. **Animation** : non testée à ce stade. Je peux essayer un modèle image vers vidéo à l'étape 2 ; sinon zoom lent de 4 % et boucle de vagues.

## Contrôle des sources (clips R1, R2, R3 et photos de la boutique)
- Le dossier « vidéos modèles 01 à 10 » est vide.
- R1 (0–3 s) : **inscription « Havie » lisible sur le socle** vers 0,6 à 1,2 s ; **tableau avec épaule nue** à partir de 2,25 s environ.
- R2a (0–1,8 s) : même tableau à l'épaule nue de 0,2 s à 1,8 s.
- R2b (7,2–8,6 s) : **inscription « Havie » lisible sur le socle**.
- R1b (12–13 s) : chambre éclairée en rouge (limite « chambre rouge »).
- `nelyvo_home_1/2/3.jpg` : inscription « Havie » sur le socle ; la lampe de home_2 et home_3 a aussi un bouton ovale que n'a pas la photo de référence.
- R3 : propre (bureau, aucune personne ni texte), 404 × 720 seulement.
- Aucun filigrane flou détecté dans les passages indiqués.
- Ton document de sélection indique que les droits sur les médias de la boutique sont à confirmer auprès de Carole.
