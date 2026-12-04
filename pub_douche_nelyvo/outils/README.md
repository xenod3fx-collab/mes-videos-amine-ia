# Outils — montage de la pub « douche » (essais du 2026-12-04)

Pipeline retenu, dans l'ordre :

1. `p1b_propainter.py` : effacement du texte incrusté (Replicate `jd7h/propainter`, vidéo + masque statique), puis recollage dans la zone du masque.
2. `p2_suivi_socle.py` : suivi du socle de la lampe (ECC affine) depuis une image de référence.
3. `p3_logo.py` + `p3b_rendre_AB.py` : effacement du lettrage d'origine et pose du logo Nelyvo suivi (occlusion par la main).
4. `p4_dernier_plan.py` : animation du dernier plan (lampe seule) via Replicate `bytedance/seedance-1-lite`.
5. `p5_plan_final.py` : suivi du socle sur le clip IA, logo, assemblage des 176 images.
6. `p6_texte_fr.py` + `p7_encoder.py` : texte français (Playfair Display), agrandissement 1080×1920, bruit blanc, encodage.

Essais abandonnés (gardés pour mémoire) : `p1_effacer_texte.py` (Telea luminance/chrominance), `unmix_test.py` (démélange de l'alpha), `p3c_havie_debut.py` (template matching).

Les médias (`src/`, `work/`, `out/`) ne sont pas versionnés.
