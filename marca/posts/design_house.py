"""Carruseles de Instagram para la serie Design House Guatemala.

Por estudio: 01 portada (foto + título del estudio), 02 ficha de créditos,
03.. fotos a sangre. Además una portada de serie y la simulación del perfil.
Lee los proyectos con grupo "design-house" de portafolio/portafolio.yaml.

Uso:  python3 marca/posts/design_house.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generar_posts import (CARBON, GRIS_CLARO, HUESO, LOGOS, M, MONO, MONO_L, SANS, SANS_EL,  # noqa: E402
                           SANS_L, TRAVERTINO, H, W, F, espaciado, isotipo, simular_perfil)

RAIZ = Path(__file__).resolve().parents[2]
PROYECTOS = RAIZ / "portafolio" / "proyectos"
SALIDA = RAIZ / "marca" / "posts" / "design_house"
ARROBA = "@portico.fa"


def recorte(img: Image.Image, cx=0.5, cy=0.5) -> Image.Image:
    """Recorte 4:5 con punto de encuadre horizontal y vertical."""
    img = img.convert("RGB")
    w, h = img.size
    if w / h > W / H:
        nw = int(h * W / H)
        x0 = int((w - nw) * cx)
        img = img.crop((x0, 0, x0 + nw, h))
    else:
        nh = int(w * H / W)
        y0 = int((h - nh) * cy)
        img = img.crop((0, y0, w, y0 + nh))
    return img.resize((W, H), Image.LANCZOS)


def degradado_inferior(im: Image.Image, desde=0.55, fuerza=0.78) -> Image.Image:
    """Oscurece la parte baja para que el título se lea (opaco, sin transparencias en PDF)."""
    capa = Image.new("RGB", (W, H), CARBON)
    m = Image.new("L", (1, H))
    for y in range(H):
        t = max(0.0, (y / H - desde) / (1 - desde))
        m.putpixel((0, y), int(255 * fuerza * t ** 1.4))
    return Image.composite(capa, im, m.resize((W, H)))


def degradado_superior(im: Image.Image, hasta=0.16, fuerza=0.6) -> Image.Image:
    capa = Image.new("RGB", (W, H), CARBON)
    m = Image.new("L", (1, H))
    for y in range(H):
        t = max(0.0, 1 - (y / H) / hasta)
        m.putpixel((0, y), int(255 * fuerza * t ** 1.3))
    return Image.composite(capa, im, m.resize((W, H)))


def portada(foto: Path, estudio: str, num: str, cx=0.5, cy=0.5) -> Image.Image:
    im = degradado_superior(degradado_inferior(recorte(Image.open(foto), cx, cy)))
    d = ImageDraw.Draw(im)
    espaciado(d, (M, M), f"DESIGN HOUSE GUATEMALA — {num}", F(MONO, 22), 5, HUESO)
    y = H - M - 250
    d.text((M - 5, y), estudio, font=F(SANS_EL, 104 if len(estudio) < 14 else 84), fill=HUESO)
    espaciado(d, (M, H - M - 40), "FOTOGRAFÍA — PÓRTICO", F(MONO_L, 22), 4, GRIS_CLARO)
    return im


def completa(foto: Path, titulo: str) -> Image.Image:
    """La foto entera, sin recorte, sobre fondo carbón (para fotos horizontales)."""
    im = Image.new("RGB", (W, H), CARBON)
    f = Image.open(foto).convert("RGB")
    ancho = W
    alto = int(f.height * ancho / f.width)
    if alto > H - 2 * M:
        alto = H - 2 * M
        ancho = int(f.width * alto / f.height)
    f = f.resize((ancho, alto), Image.LANCZOS)
    im.paste(f, ((W - ancho) // 2, (H - alto) // 2))
    d = ImageDraw.Draw(im)
    espaciado(d, (M, M), titulo.upper(), F(MONO, 22), 5, TRAVERTINO)
    espaciado(d, (M, H - M - 26), "FOTOGRAFÍA — PÓRTICO", F(MONO_L, 20), 4, GRIS_CLARO)
    return im


def ficha(p: dict, num: str) -> Image.Image:
    im = Image.new("RGB", (W, H), CARBON)
    d = ImageDraw.Draw(im)
    espaciado(d, (M, M + 10), f"ESPACIO {num}", F(MONO, 22), 5, TRAVERTINO)
    d.text((M - 6, 330), p["titulo"], font=F(SANS_EL, 96 if len(p["titulo"]) < 14 else 76), fill=HUESO)
    # descripción en líneas
    f = F(SANS_L, 34)
    palabras, lineas, actual = p.get("descripcion", "").split(), [], ""
    for w_ in palabras:
        prueba = (actual + " " + w_).strip()
        if d.textlength(prueba, font=f) > W - 2 * M:
            lineas.append(actual)
            actual = w_
        else:
            actual = prueba
    if actual:
        lineas.append(actual)
    y = 480
    for l in lineas[:5]:
        d.text((M, y), l, font=f, fill=GRIS_CLARO)
        y += 48
    y = max(y + 50, 820)
    d.line([(M, y), (W - M, y)], fill=HUESO, width=2)
    y += 30
    autor = p["autor"] if p["autor"] != "Pendiente" else "Por confirmar"
    for et, val in [("AUTOR", autor), ("EXPOSICIÓN", "Design House Guatemala"),
                    ("AÑO", str(p["anio"])), ("FOTOGRAFÍA", "Pórtico")]:
        espaciado(d, (M, y + 4), et, F(MONO_L, 20), 4, TRAVERTINO)
        d.text((M + 260, y), val, font=F(SANS, 28), fill=HUESO)
        y += 58
    iso = isotipo(40, "hueso")
    im.paste(iso, (M, H - M - iso.height), iso)
    espaciado(d, (W - M, H - M - 26), ARROBA.upper(), F(MONO_L, 20), 4, GRIS_CLARO, ancla="der")
    return im


def portada_serie(fotos: list[Path]) -> Image.Image:
    """Post de apertura: mosaico de 4 espacios + título de la serie."""
    im = Image.new("RGB", (W, H), CARBON)
    lado = 400
    x0 = (W - 2 * lado - 12) // 2
    for i, f in enumerate(fotos[:4]):
        t = recorte(Image.open(f)).resize((lado, int(lado * H / W)))
        t = t.crop((0, 0, lado, lado))
        im.paste(t, (x0 + (i % 2) * (lado + 12), 180 + (i // 2) * (lado + 12)))
    d = ImageDraw.Draw(im)
    espaciado(d, (M, M), "SERIE — 2026", F(MONO, 22), 5, TRAVERTINO)
    y = 180 + 2 * lado + 12 + 50
    d.text((M - 5, y), "Design House", font=F(SANS_EL, 92), fill=HUESO)
    d.text((M - 5, y + 100), "Guatemala", font=F(SANS_EL, 92), fill=HUESO)
    iso = isotipo(40, "hueso")
    im.paste(iso, (W - M - iso.width, H - M - iso.height - 40), iso)
    espaciado(d, (W - M, H - M - 26), ARROBA.upper(), F(MONO_L, 20), 4, GRIS_CLARO, ancla="der")
    return im


def texto_post(p: dict) -> str:
    autor = p["autor"] if p["autor"] != "Pendiente" else "[estudio por confirmar]"
    desc = p.get("descripcion", "").strip()
    return (f"## {p['titulo']}\n\n{desc}\n\n"
            f"Estudio: {autor} (@cuenta_del_estudio)\n"
            f"Exposición: Design House Guatemala (@cuenta_design_house)\n"
            f"Fotografía: {ARROBA}\n\n"
            "#designhouseguatemala #interiorismo #arquitecturaguatemala "
            "#fotografiaarquitectonica #diseñointerior\n")


# encuadre de la portada de cada carrusel (x, y) para fotos horizontales
ENCUADRE = {"dh-aura": (0.5, 0.5), "dh-equilatero": (0.28, 0.5), "dh-meraki": (0.45, 0.5),
            "dh-par": (0.5, 0.5), "dh-tzol": (0.45, 0.5), "dh-due": (0.4, 0.5),
            "dh-g-canton": (0.3, 0.5), "dh-tejido-urbano": (0.5, 0.5)}


def main():
    d = yaml.safe_load((RAIZ / "portafolio" / "portafolio.yaml").read_text(encoding="utf-8"))
    dh = [p for p in d["proyectos"] if p.get("grupo") == "design-house"]
    SALIDA.mkdir(parents=True, exist_ok=True)
    portadas, textos = [], ["# Design House Guatemala — textos para Instagram\n",
                            "Reemplazar las @ entre paréntesis por las cuentas reales antes de publicar.\n"]
    for n, p in enumerate(dh, 1):
        num = f"{n:02d}"
        carpeta = PROYECTOS / p["id"]
        fotos = [carpeta / p["portada"]] + [carpeta / x for x in p.get("galeria", []) + p.get("plena", [])]
        dest = SALIDA / f"{num}_{p['id'].replace('dh-', '')}"
        dest.mkdir(exist_ok=True)
        cx, cy = ENCUADRE.get(p["id"], (0.5, 0.5))
        cover = portada(fotos[0], p["titulo"], num, cx, cy)
        cover.save(dest / "01_portada.jpg", quality=93)
        ficha(p, num).save(dest / "02_ficha.jpg", quality=93)
        for i, f in enumerate(fotos, 3):
            img = Image.open(f)
            if f == fotos[0] and img.width > img.height:
                completa(f, p["titulo"]).save(dest / f"{i:02d}_foto.jpg", quality=93)
            else:
                recorte(img, 0.5).save(dest / f"{i:02d}_foto.jpg", quality=93)
        portadas.append(cover)
        textos.append(texto_post(p))
    serie = portada_serie([PROYECTOS / p["id"] / p["portada"] for p in dh])
    serie.save(SALIDA / "00_serie.jpg", quality=93)
    (SALIDA / "Textos_Instagram.md").write_text("\n".join(textos), encoding="utf-8")
    # En el perfil, lo último publicado queda arriba a la izquierda
    feed = [serie] + portadas
    simular_perfil(list(reversed(feed))[:9], LOGOS / "portico_perfil_redes.png",
                   SALIDA / "simulacion_perfil.jpg")
    print("Listo:", SALIDA)


if __name__ == "__main__":
    main()
