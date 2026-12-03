"""Carrusel de presentación de Pórtico para Instagram (5 láminas, 4:5).

Uso:  python3 marca/posts/presentacion.py
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generar_posts import (CARBON, GRIS, GRIS_CLARO, HUESO, LOGOS, M, MONO, MONO_L, SANS,  # noqa: E402
                           SANS_EL, SANS_L, TRAVERTINO, H, W, F, espaciado, isotipo)
from design_house import degradado_inferior, degradado_superior, recorte  # noqa: E402

RAIZ = Path(__file__).resolve().parents[2]
SALIDA = RAIZ / "marca" / "posts" / "presentacion"
FOTO = RAIZ / "portafolio" / "proyectos" / "dh-par" / "fachada-lunas.jpg"


def pie(d, n, claro=False):
    col = GRIS if claro else GRIS_CLARO
    espaciado(d, (M, H - M - 26), "@PORTICO.FA", F(MONO_L, 20), 4, col)
    espaciado(d, (W - M, H - M - 26), f"{n} / 5", F(MONO_L, 20), 4, col, ancla="der")


def lamina1():
    im = degradado_superior(degradado_inferior(recorte(Image.open(FOTO), 0.5, 0.35), desde=0.45, fuerza=0.85))
    logo = Image.open(LOGOS / "portico_logo_horizontal_hueso.png").convert("RGBA")
    logo = logo.crop(logo.getbbox())
    logo = logo.resize((380, int(logo.height * 380 / logo.width)), Image.LANCZOS)
    im.paste(logo, (M, M), logo)
    d = ImageDraw.Draw(im)
    y = H - M - 330
    for l in ["Fotografía y video", "de arquitectura"]:
        d.text((M - 5, y), l, font=F(SANS_EL, 84), fill=HUESO)
        y += 96
    espaciado(d, (M, y + 30), "CIUDAD DE GUATEMALA", F(MONO, 22), 5, TRAVERTINO)
    espaciado(d, (M, H - M - 26), "OBRA: PAR STUDIO", F(MONO_L, 18), 4, GRIS_CLARO)
    espaciado(d, (W - M, H - M - 26), "DESLIZA  →", F(MONO, 22), 4, HUESO, ancla="der")
    return im


def lamina2():
    im = Image.new("RGB", (W, H), HUESO)
    d = ImageDraw.Draw(im)
    espaciado(d, (M, M + 10), "QUIÉNES SOMOS", F(MONO, 22), 5, CARBON)
    y = 360
    for l in ["Documentamos", "la arquitectura", "tal como fue", "pensada."]:
        d.text((M - 5, y), l, font=F(SANS_EL, 96), fill=CARBON)
        y += 110
    y += 40
    for l in ["La obra es la protagonista: crédito siempre",
              "al autor, color fiel y cero filtros."]:
        d.text((M, y), l, font=F(SANS_L, 32), fill=GRIS)
        y += 46
    pie(d, 2, claro=True)
    return im


def lamina3():
    im = Image.new("RGB", (W, H), CARBON)
    d = ImageDraw.Draw(im)
    espaciado(d, (M, M + 10), "QUÉ HACEMOS", F(MONO, 22), 5, TRAVERTINO)
    servicios = [
        ("01", "Obra terminada", "Fotografía y reels en una sola sesión,", "para portafolio, redes y concursos."),
        ("02", "Documentación de obra", "Avance mensual en foto y reel,", "desde los mismos puntos."),
        ("03", "Listados inmobiliarios", "Fotos y reels para vender o rentar,", "listos en 48 horas."),
    ]
    y = 260
    for n, t, a, b in servicios:
        d.line([(M, y), (W - M, y)], fill=(70, 67, 62), width=2)
        espaciado(d, (M, y + 30), n, F(MONO, 22), 4, TRAVERTINO)
        d.text((M + 90, y + 18), t, font=F(SANS_L, 52), fill=HUESO)
        d.text((M + 92, y + 92), a, font=F(SANS_L, 28), fill=GRIS_CLARO)
        d.text((M + 92, y + 132), b, font=F(SANS_L, 28), fill=GRIS_CLARO)
        y += 250
    d.line([(M, y), (W - M, y)], fill=(70, 67, 62), width=2)
    pie(d, 3)
    return im


def lamina4():
    im = Image.new("RGB", (W, H), TRAVERTINO)
    d = ImageDraw.Draw(im)
    espaciado(d, (M, M + 10), "CÓMO TRABAJAMOS", F(MONO, 22), 5, CARBON)
    pasos = [("1", "Llamada de 20 min", "Qué destacar, uso del material y fecha."),
             ("2", "Sesión", "Luz natural, foto y video en la misma visita."),
             ("3", "Edición", "Color fiel a la obra, sin filtros."),
             ("4", "Entrega", "De 48 horas a 10 días según el paquete.")]
    y = 270
    for n, t, txt in pasos:
        d.text((M - 4, y - 14), n, font=F(SANS_EL, 120), fill=CARBON)
        d.text((M + 120, y), t, font=F(SANS, 44), fill=CARBON)
        d.text((M + 122, y + 62), txt, font=F(SANS_L, 29), fill=(60, 52, 42))
        y += 200
    pie(d, 4, claro=True)
    return im


def lamina5():
    im = Image.new("RGB", (W, H), CARBON)
    d = ImageDraw.Draw(im)
    espaciado(d, (M, M + 10), "CONTACTO", F(MONO, 22), 5, TRAVERTINO)
    y = 380
    for l in ["Agendemos", "20 minutos."]:
        d.text((M - 5, y), l, font=F(SANS_EL, 110), fill=HUESO)
        y += 125
    y += 60
    for et, val in [("WHATSAPP", "+502 5413 1753"), ("CORREO", "info@bcarqstudio.com"),
                    ("INSTAGRAM", "@portico.fa")]:
        espaciado(d, (M, y + 6), et, F(MONO_L, 20), 4, TRAVERTINO)
        d.text((M + 260, y), val, font=F(SANS, 34), fill=HUESO)
        y += 70
    iso = isotipo(46, "hueso")
    im.paste(iso, (M, H - M - iso.height - 50), iso)
    espaciado(d, (W - M, H - M - 26), "5 / 5", F(MONO_L, 20), 4, GRIS_CLARO, ancla="der")
    return im


TEXTO = """Pórtico es un estudio de fotografía y video de arquitectura, interiorismo y obra en Ciudad de Guatemala.

Documentamos la arquitectura tal como fue pensada: la obra es la protagonista, el crédito siempre va al autor y el color es el de la obra.

· Obra terminada: fotografía y reels para portafolio, redes y concursos.
· Documentación de obra: avance mensual en foto y reel.
· Listados inmobiliarios: fotos y reels listos en 48 horas.

Agenda una llamada de 20 minutos por WhatsApp: +502 5413 1753

#fotografiaarquitectonica #arquitecturaguatemala #interiorismo #bienesraicesguatemala #guatemala
"""


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    for i, f in enumerate([lamina1, lamina2, lamina3, lamina4, lamina5], 1):
        f().save(SALIDA / f"{i:02d}.jpg", quality=93)
    (SALIDA / "Texto_Instagram.md").write_text("# Presentación de Pórtico\n\n" + TEXTO, encoding="utf-8")
    print("Listo:", SALIDA)


if __name__ == "__main__":
    main()
