"""Recrée le logo AfriMarket (carré arrondi, dégradé cyan -> bleu marine, forme centrale)
à partir de la description visuelle fournie, faute de pouvoir récupérer le fichier original.
Produit un PNG haute résolution avec fond transparent autour du carré arrondi.
"""
from PIL import Image, ImageDraw
import numpy as np

SIZE = 1024
SS = 2  # supersampling pour des bords lisses
S = SIZE * SS

CYAN = (33, 172, 227)      # coin haut-gauche du dégradé
NAVY = (26, 32, 90)        # coin bas-droit du dégradé
NAVY_DARK = (14, 20, 60)   # léger liseré plus sombre (effet de profondeur)
WHITE = (255, 255, 255)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def diagonal_gradient(size, c1, c2):
    x = np.linspace(0, 1, size)
    y = np.linspace(0, 1, size)
    xx, yy = np.meshgrid(x, y)
    t = (xx + yy) / 2
    c1 = np.array(c1, dtype=np.float32)
    c2 = np.array(c2, dtype=np.float32)
    arr = c1[None, None, :] + (c2 - c1)[None, None, :] * t[:, :, None]
    return Image.fromarray(arr.astype(np.uint8), mode="RGB")


def rounded_mask(size, radius):
    mask = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle([0, 0, size - 1, size - 1], radius=radius, fill=255)
    return mask


# 1) Fond carré arrondi avec dégradé
gradient = diagonal_gradient(S, CYAN, NAVY)
mask_outer = rounded_mask(S, radius=int(S * 0.22))

canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))
canvas.paste(gradient, (0, 0), mask_outer)

# liseré légèrement plus sombre sur le pourtour (profondeur)
border = Image.new("RGBA", (S, S), (0, 0, 0, 0))
bd = ImageDraw.Draw(border)
bd.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 0.22), outline=NAVY_DARK, width=int(S * 0.012))
canvas.alpha_composite(border)

# 2) Grand cercle blanc central (légèrement décentré vers le bas)
circle_d = ImageDraw.Draw(canvas)
cx, cy = S / 2, S * 0.56
r = S * 0.34
circle_d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE)

# 3) Ovale plein (dégradé) au centre du cercle blanc, décalé vers le bas
ex, ey = cx, cy + r * 0.14
erx, ery = r * 0.60, r * 0.66
ellipse_mask = Image.new("L", (S, S), 0)
emd = ImageDraw.Draw(ellipse_mask)
emd.ellipse([ex - erx, ey - ery, ex + erx, ey + ery], fill=255)
canvas.paste(gradient, (0, 0), ellipse_mask)

# 4) Tab / languette bleue partant du haut du carré vers le bas, entrant dans le cercle blanc
# (dessinée en dernier pour recouvrir proprement le haut de l'ovale, sans coutures)
tab_w = S * 0.115
tab_top = S * 0.06
tab_bottom = ey - ery + S * 0.03
tab_left = cx - tab_w / 2
tab_right = cx + tab_w / 2
tab_grad = diagonal_gradient(S, CYAN, NAVY).crop((int(tab_left), int(tab_top), int(tab_right), int(tab_bottom)))
tab_mask = Image.new("L", (S, S), 0)
tmd = ImageDraw.Draw(tab_mask)
tmd.rounded_rectangle([tab_left, tab_top, tab_right, tab_bottom], radius=tab_w / 2, fill=255)
canvas.paste(tab_grad, (int(tab_left), int(tab_top)), tab_mask.crop((int(tab_left), int(tab_top), int(tab_right), int(tab_bottom))))

# Downscale (anti-aliasing par supersampling)
final = canvas.resize((SIZE, SIZE), Image.LANCZOS)
final.save("logo_afrimarket.png")

# Version "icône" carrée sur fond blanc (utile pour PPT/PDF sur fond clair)
white_bg = Image.new("RGBA", (SIZE, SIZE), (255, 255, 255, 255))
white_bg.alpha_composite(final)
white_bg.convert("RGB").save("logo_afrimarket_fond_blanc.png")

print("Logo généré : logo_afrimarket.png / logo_afrimarket_fond_blanc.png")
