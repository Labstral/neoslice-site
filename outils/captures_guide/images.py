"""Prépare les images du guide à partir des captures (double définition).

- marges propres autour des éléments capturés seuls ;
- images très hautes remises sur deux colonnes (lisibles une fois agrandies) ;
- vue 3D et panneau côte à côte quand les deux vont ensemble ;
- vue d'ensemble numérotée.
Usage : python images.py <dossier des captures>
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageStat

CAP = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "captures"
DEST = Path(__file__).resolve().parents[2] / "assets" / "img" / "guide"
if len(sys.argv) > 2:
    DEST = DEST / sys.argv[2]          # ex. « en » pour la version anglaise
DEST.mkdir(parents=True, exist_ok=True)
F = 2          # captures faites à l'échelle 2
MARGE = 28     # marge ajoutée autour d'un élément (pixels réels)


def ouvrir(nom):
    return Image.open(CAP / f"{nom}.png").convert("RGB")


def fond(im):
    return im.getpixel((min(4, im.width - 1), im.height // 2))


def marge(im, m=MARGE, couleur=None):
    c = couleur or fond(im)
    out = Image.new("RGB", (im.width + 2 * m, im.height + 2 * m), c)
    out.paste(im, (m, m))
    return out


def ligne_calme(im, y0, y1):
    """Ligne horizontale la plus uniforme entre y0 et y1 (pour couper sans trancher un texte)."""
    meilleur, score = (y0 + y1) // 2, 1e9
    for y in range(y0, y1, 2):
        bande = im.crop((0, y, im.width, y + 2))
        s = sum(ImageStat.Stat(bande).stddev)
        if s < score:
            meilleur, score = y, s
    return meilleur


def deux_colonnes(im, ecart=36):
    y = ligne_calme(im, int(im.height * 0.42), int(im.height * 0.58))
    haut, bas = im.crop((0, 0, im.width, y)), im.crop((0, y, im.width, im.height))
    out = Image.new("RGB", (im.width * 2 + ecart, max(haut.height, bas.height)), fond(im))
    out.paste(haut, (0, 0))
    out.paste(bas, (im.width + ecart, 0))
    return out


def cote_a_cote(gauche, droite, ecart=24):
    h = max(gauche.height, droite.height)
    out = Image.new("RGB", (gauche.width + ecart + droite.width, h), fond(droite))
    out.paste(gauche, (0, (h - gauche.height) // 2))
    out.paste(droite, (gauche.width + ecart, (h - droite.height) // 2))
    return out


def sans_vide_bas(im, garde=24):
    """Retire le fond uni sous le dernier élément."""
    c = fond(im)
    y = im.height - 1
    while y > 0:
        bande = im.crop((0, y, im.width, y + 1))
        if max(abs(a - b) for px in bande.getdata() for a, b in zip(px, c)) > 18:
            break
        y -= 1
    return im.crop((0, 0, im.width, min(im.height, y + garde)))


def rogner(im, box):
    return im.crop(tuple(v * F for v in box))


tailles = {}


def enregistrer(nom, im, largeur_max=2400):
    if im.width > largeur_max:
        im = im.resize((largeur_max, round(im.height * largeur_max / im.width)), Image.LANCZOS)
    im.save(DEST / f"{nom}.webp", "WEBP", quality=90, method=6)
    tailles[nom] = im.size


enregistrer("bienvenue", ouvrir("00_bienvenue"))
enregistrer("tutoriel", rogner(ouvrir("00_tutoriel_1"), (0, 52, 770, 560)))
enregistrer("etape1-configuration", marge(ouvrir("c_config")))
enregistrer("etape2-import", marge(ouvrir("c_import")))
enregistrer("etape3-instruction", marge(ouvrir("c_instruction")))
enregistrer("analyse", marge(ouvrir("c_analyse")))
enregistrer("vue-3d", ouvrir("c_vue3d"))
enregistrer("parametres", marge(ouvrir("c_parametres")))
enregistrer("comparateur", ouvrir("06_comparateur"))
enregistrer("orientation", cote_a_cote(ouvrir("c_orientation_vue"), marge(sans_vide_bas(ouvrir("c_orientation_panneau")))))
barre = ouvrir("c_barre")
enregistrer("barre-export", marge(barre.crop((barre.width - 1000, 0, barre.width, barre.height))))
enregistrer("export-resultat", ouvrir("08_export_resultat"))
enregistrer("serie", ouvrir("c_serie_vue"))
enregistrer("reglages", ouvrir("c_reglages"))
enregistrer("activation-pro", ouvrir("11_activation_pro"))
enregistrer("modules", ouvrir("12_modules"))
enregistrer("diagnostic", ouvrir("13_diagnostic"))
for cle, nom in (("dashboard", "tableau-de-bord"), ("spools", "bobines"), ("quote", "devis"),
                 ("orders", "commandes"), ("invoice", "facturation"), ("library", "bibliotheque"),
                 ("journal", "journal")):
    enregistrer(f"pro-{nom}", ouvrir(f"14_pro_{cle}"))
enregistrer("neogen-porte-cle", cote_a_cote(ouvrir("c_neogen_porte_cle_vue"), ouvrir("c_neogen_porte_cle_panneau")))
enregistrer("neogen-qrcode", cote_a_cote(ouvrir("c_neogen_qrcode_vue"), ouvrir("c_neogen_qrcode_panneau")))
enregistrer("neogen-recherche", ouvrir("c_neogen_recherche"))
enregistrer("oen", ouvrir("16_oen"))
enregistrer("plusieurs-pieces", ouvrir("c_plusieurs_vue"))
enregistrer("carte-fragilite", ouvrir("c_fragilite_vue"))

# Vue d'ensemble numérotée
im = ouvrir("05_genere")
d = ImageDraw.Draw(im)
try:
    police = ImageFont.truetype("seguisb.ttf", 22 * F)
except Exception:
    police = ImageFont.load_default()
for n, x, y in [(1, 905, 26), (2, 330, 80), (3, 1230, 195), (4, 640, 560),
                (5, 1578, 245), (6, 1090, 980), (7, 470, 905)]:
    x, y, r = x * F, y * F, 17 * F
    d.ellipse((x - r - 4, y - r - 4, x + r + 4, y + r + 4), fill="#ffffff")
    d.ellipse((x - r, y - r, x + r, y + r), fill="#ff6a2c")
    d.text((x, y), str(n), fill="#ffffff", font=police, anchor="mm")
enregistrer("ecran-numerote", im)

for k, v in sorted(tailles.items()):
    print(k, v[0], v[1])
