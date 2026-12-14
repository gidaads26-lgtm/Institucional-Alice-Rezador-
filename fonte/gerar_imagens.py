"""Gera og-image.jpg (1200x630), apple-touch-icon.png (180) e favicon-32.png em ../site.

As fontes do site (Playfair e Albert Sans) não estão disponíveis aqui, então a imagem
usa Bitter e Inter, que são parecidas. Rode: python3 gerar_imagens.py
"""
import pathlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = pathlib.Path(__file__).resolve().parent
SAIDA = AQUI.parent / "site"
BITTER = "/usr/share/fonts/truetype/google-fonts/ofl/bitter/Bitter[wght].ttf"
INTER = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
INTER_SB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"

FLORESTA = (30, 51, 36); VERDE = (53, 92, 62); MARFIM = (242, 239, 232)
NEVOA = (203, 211, 196); ROSE = (226, 182, 178); TINTA = (19, 34, 25)
S = 2  # supersample


def bitter(tam, peso="Medium"):
    f = ImageFont.truetype(BITTER, tam * S)
    try:
        f.set_variation_by_name(peso)
    except Exception:
        pass
    return f


def inter(tam, semi=False):
    return ImageFont.truetype(INTER_SB if semi else INTER, tam * S)


def carta(d, caixa, cor=VERDE, giro=0, base=None):
    """Desenha um cartão arredondado girado numa camada própria e cola em base."""
    x0, y0, x1, y1 = [v * S for v in caixa]
    w, h = x1 - x0, y1 - y0
    cam = Image.new("RGBA", (w + 80 * S, h + 80 * S), (0, 0, 0, 0))
    dc = ImageDraw.Draw(cam)
    sombra = Image.new("RGBA", cam.size, (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle((40 * S, 52 * S, 40 * S + w, 52 * S + h), 22 * S, fill=(8, 16, 10, 110))
    sombra = sombra.filter(ImageFilter.GaussianBlur(18 * S))
    cam = Image.alpha_composite(cam, sombra)
    dc = ImageDraw.Draw(cam)
    dc.rounded_rectangle((40 * S, 40 * S, 40 * S + w, 40 * S + h), 22 * S, fill=cor + (255,), outline=(242, 239, 232, 60), width=2 * S)
    return cam, (x0 - 40 * S, y0 - 40 * S)


def og():
    W, H = 1200, 630
    im = Image.new("RGBA", (W * S, H * S), FLORESTA + (255,))
    d = ImageDraw.Draw(im)
    # contornos de cartões ao fundo (elemento de assinatura)
    for i, (gx, gy, r) in enumerate([(-80, 330, -8), (930, -120, 10)]):
        c = Image.new("RGBA", (520 * S, 520 * S), (0, 0, 0, 0))
        ImageDraw.Draw(c).rounded_rectangle((10 * S, 10 * S, 510 * S, 510 * S), 60 * S, outline=(203, 211, 196, 40), width=2 * S)
        c = c.rotate(r, resample=Image.BICUBIC, expand=True)
        im.alpha_composite(c, (gx * S, gy * S))

    # foto no centro (o WhatsApp corta a imagem em quadrado pelo meio)
    foto = Image.open(AQUI / "fotos" / "hero.jpg").convert("RGB")
    fw, fh = 352, 430
    fx, fy = (W - fw) // 2, 100
    # recorte que cobre a moldura, centrado no rosto
    esc = max(fw * S / foto.width, fh * S / foto.height)
    alvo = foto.resize((round(foto.width * esc), round(foto.height * esc)), Image.LANCZOS)
    x0 = (alvo.width - fw * S) // 2
    y0 = min(alvo.height - fh * S, round((alvo.height - fh * S) * 0.3))
    alvo = alvo.crop((x0, y0, x0 + fw * S, y0 + fh * S))
    masc = Image.new("L", (fw * S, fh * S), 0)
    ImageDraw.Draw(masc).rounded_rectangle((0, 0, fw * S, fh * S), 36 * S, fill=255)
    im.paste(alvo, (fx * S, fy * S), masc)

    # esquerda: nome e profissão
    d = ImageDraw.Draw(im)
    d.text((70 * S, 170 * S), "Alice", font=bitter(68), fill=MARFIM)
    d.text((70 * S, 250 * S), "Rezador", font=bitter(68), fill=MARFIM)
    d.text((72 * S, 345 * S), "Psicanalista e", font=inter(23), fill=NEVOA)
    d.text((72 * S, 377 * S), "Hipnoterapeuta Clínica", font=inter(23), fill=NEVOA)

    # direita: pilha de cartões verdes com a frase e a cidade
    cartoes = [
        ((808, 150, 1140, 262), -2.5, ["Ansiedade, depressão", "e dores emocionais"], VERDE, MARFIM),
        ((828, 282, 1140, 368), 1.8, ["Jaú/SP e online"], VERDE, MARFIM),
        ((812, 392, 1150, 470), -1.2, ["Agende pelo WhatsApp"], ROSE, FLORESTA),
    ]
    for caixa, giro, linhas, cor, cor_txt in cartoes:
        cam, pos = carta(d, caixa, cor)
        dc = ImageDraw.Draw(cam)
        ty = 40 * S + ((caixa[3] - caixa[1]) * S - len(linhas) * 34 * S) // 2
        for ln in linhas:
            dc.text((40 * S + 26 * S, ty), ln, font=inter(24 if cor == ROSE else 25, semi=(cor == ROSE)), fill=cor_txt)
            ty += 34 * S
        cam = cam.rotate(giro, resample=Image.BICUBIC, expand=False)
        im.alpha_composite(cam, pos)

    im = im.convert("RGB").resize((W, H), Image.LANCZOS)
    im.save(SAIDA / "og-image.jpg", quality=86, progressive=True)


def icone(tam, arquivo, letras):
    im = Image.new("RGBA", (tam * 4, tam * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    raio = tam * 4 // 5 if tam < 64 else 0
    d.rounded_rectangle((0, 0, tam * 4, tam * 4), raio, fill=FLORESTA)
    if tam >= 64:
        # cartão verde girado com borda rosé, eco da pilha de cartões
        c = Image.new("RGBA", (tam * 4, tam * 4), (0, 0, 0, 0))
        ImageDraw.Draw(c).rounded_rectangle((tam * .6, tam * .7, tam * 3.4, tam * 3.3), tam * .35, fill=VERDE, outline=ROSE, width=tam // 30)
        im.alpha_composite(c.rotate(-6, resample=Image.BICUBIC))
    f = ImageFont.truetype(BITTER, int(tam * (1.55 if tam >= 64 else 2.6)))
    try:
        f.set_variation_by_name("Medium")
    except Exception:
        pass
    b = d.textbbox((0, 0), letras, font=f)
    d.text(((tam * 4 - (b[2] - b[0])) / 2 - b[0], (tam * 4 - (b[3] - b[1])) / 2 - b[1]), letras, font=f, fill=MARFIM)
    im.resize((tam, tam), Image.LANCZOS).save(SAIDA / arquivo)


if __name__ == "__main__":
    SAIDA.mkdir(exist_ok=True)
    og()
    icone(180, "apple-touch-icon.png", "AR")
    icone(32, "favicon-32.png", "A")
    print("imagens geradas em", SAIDA)
