"""Gera o site de Alice Rezador a partir do template.

Como usar:  python3 build.py
Saída:      ../site/index.html (com fotos embutidas) + imagem de compartilhamento e ícones.

Para atualizar dados, mude as constantes abaixo e rode de novo.
"""
import base64, html, json, pathlib, datetime, subprocess, sys, urllib.parse

AQUI = pathlib.Path(__file__).resolve().parent
SAIDA = AQUI.parent / "site"

# ---------------- dados da profissional ----------------
NOME = "Alice Rezador"
PROFISSAO = "Psicanalista e Hipnoterapeuta Clínica"
WHATSAPP = "5514981324156"          # só números, com DDI e DDD
INSTAGRAM = "https://www.instagram.com/alicerezador/"
ENDERECO = {
    "rua": "Travessa José Veríssimo, 26",
    "bairro": "Vila Assis",
    "cidade": "Jaú",
    "uf": "SP",
    "cep": "17210-328",
}
# Domínio final (sem barra no fim). Troque quando o endereço definitivo existir.
DOMINIO = "https://institucional-alice-rezador.vercel.app"
# Aumente a cada troca da imagem de compartilhamento (o WhatsApp guarda a prévia em cache).
OG_V = 2

# Link do perfil no Google Meu Negócio. Enquanto não existir, abre uma busca no Google Maps.
GOOGLE_NEGOCIO = None

# Fotos (até 1000px de largura, já comprimidas na pasta fotos/)
FOTO_HERO = "fotos/hero.jpg"
FOTO_SOBRE = "fotos/sobre.jpg"
FOTO_CONSULTORIO = "fotos/consultorio.jpg"

# Depoimentos reais e autorizados. Deixe a lista vazia para esconder a seção.
# Formato: {"nome": "Maria S.", "tema": "Ansiedade", "texto": "...", "foto": None}
DEPOIMENTOS = []

TITLE = f"{NOME} | {PROFISSAO}"
DESC = ("Psicanalista e hipnoterapeuta clínica em Jaú/SP. Consultas presenciais e online "
        "para ansiedade, depressão e dores emocionais.")
# Mensagens prontas do WhatsApp (as mesmas do JavaScript do template)
MSG_WA = {
    "agendar": "Olá, Alice! Vim pelo site e gostaria de agendar uma consulta de avaliação.",
    "duvida": "Olá, Alice! Vim pelo site e tenho uma dúvida antes de agendar.",
}
# --------------------------------------------------------


def data_uri(caminho):
    dados = (AQUI / caminho).read_bytes()
    tipo = "image/png" if caminho.endswith(".png") else "image/jpeg"
    return f"data:{tipo};base64," + base64.b64encode(dados).decode()


def endereco_linha():
    e = ENDERECO
    return f"{e['rua']}, {e['bairro']}, {e['cidade']}/{e['uf']}, CEP {e['cep']}"


def mapa_url(com_nome=False):
    e = ENDERECO
    q = f"{e['rua']}, {e['bairro']}, {e['cidade']} {e['uf']}, {e['cep']}"
    if com_nome:
        q = f"{NOME}, {q}"
    return "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(q)


def bloco_consultorio():
    if FOTO_CONSULTORIO:
        return (f'<img src="{data_uri(FOTO_CONSULTORIO)}" alt="Sala de atendimento do consultório de {NOME} em Jaú/SP, com poltrona, mesa e cortina azul" '
                f'width="1000" height="750">')
    return ('<div class="consultorio-vazio"><svg class="ico" aria-hidden="true"><use href="#i-folha"/></svg>'
            f'<b>Consultório na {ENDERECO["bairro"]}</b><span>{ENDERECO["cidade"]}/{ENDERECO["uf"]}</span></div>')


def bloco_depoimentos():
    if not DEPOIMENTOS:
        return ""
    cards = []
    for d in DEPOIMENTOS[:3]:
        nome = html.escape(d["nome"])
        if d.get("foto"):
            av = f'<span class="avatar"><img src="{data_uri(d["foto"])}" alt="" width="44" height="44"></span>'
        else:
            av = f'<span class="avatar" aria-hidden="true">{nome[:1]}</span>'
        cards.append(
            f'<figure class="depo rv"><blockquote>“{html.escape(d["texto"])}”</blockquote>'
            f'<footer>{av}<span><b>{nome}</b><br><small>{html.escape(d["tema"])}</small></span></footer></figure>')
    return ('<section class="sec depo" id="depoimentos" aria-labelledby="t-depo"><div class="wrap">'
            '<div class="cab"><h2 class="rv-t" id="t-depo">Quem passou por aqui</h2></div>'
            f'<div class="depo__grid">{"".join(cards)}</div></div></section>')


def jsonld():
    e = ENDERECO
    dados = {
        "@context": "https://schema.org",
        "@type": "ProfessionalService",
        "name": f"{NOME}, {PROFISSAO}",
        "description": DESC,
        "url": DOMINIO + "/",
        "image": f"{DOMINIO}/og-image.jpg?v={OG_V}",
        "telephone": "+" + WHATSAPP,
        "address": {
            "@type": "PostalAddress",
            "streetAddress": e["rua"],
            "addressLocality": e["cidade"],
            "addressRegion": e["uf"],
            "postalCode": e["cep"],
            "addressCountry": "BR",
        },
        "areaServed": [f"{e['cidade']}/{e['uf']}", "Online"],
        "sameAs": [INSTAGRAM] + ([GOOGLE_NEGOCIO] if GOOGLE_NEGOCIO else []),
    }
    return json.dumps(dados, ensure_ascii=False).replace("</", "<\\/")


def main():
    SAIDA.mkdir(exist_ok=True)
    e = ENDERECO
    trocas = {
        "TITLE": html.escape(TITLE),
        "DESC": html.escape(DESC),
        "DOMINIO": DOMINIO,
        "OG_V": str(OG_V),
        "FOTO_HERO": data_uri(FOTO_HERO),
        "FOTO_SOBRE": data_uri(FOTO_SOBRE),
        "CONSULTORIO": bloco_consultorio(),
        "DEPOIMENTOS": bloco_depoimentos(),
        "JSONLD": jsonld(),
        "WHATSAPP": WHATSAPP,
        "INSTAGRAM": INSTAGRAM,
        "GOOGLE_NEGOCIO": GOOGLE_NEGOCIO or mapa_url(com_nome=True),
        "MAPA": mapa_url(),
        "ENDERECO_HTML": f"{html.escape(e['rua'])}, {html.escape(e['bairro'])}<br>{e['cidade']}/{e['uf']}, CEP {e['cep']}",
        "ENDERECO_LINHA": html.escape(endereco_linha()),
        "ANO": str(datetime.date.today().year),
    }
    s = (AQUI / "template.html").read_text(encoding="utf-8")
    for k, v in trocas.items():
        s = s.replace("{{" + k + "}}", v)
    # grava o link do WhatsApp direto no href (funciona mesmo sem JavaScript)
    for chave, msg in MSG_WA.items():
        url = f"https://wa.me/{WHATSAPP}?text=" + urllib.parse.quote(msg)
        s = s.replace(f'data-wa="{chave}" href="#"', f'data-wa="{chave}" href="{url}"')
    if "{{" in s:
        sys.exit("Sobrou marcador sem troca no template.")
    (SAIDA / "index.html").write_text(s, encoding="utf-8")
    print("site/index.html:", round(len(s) / 1024), "KB")
    subprocess.run([sys.executable, str(AQUI / "gerar_imagens.py")], check=True)


if __name__ == "__main__":
    main()
