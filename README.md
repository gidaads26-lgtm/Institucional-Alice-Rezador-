# Site institucional de Alice Rezador

Site de uma página para Alice Rezador, psicanalista e hipnoterapeuta clínica em Jaú/SP, com atendimento presencial e online.

## Pastas

- `site/`: o que vai para a hospedagem. O `index.html` já leva CSS, JavaScript e fotos embutidos. Ao lado dele ficam a imagem de compartilhamento (`og-image.jpg`) e os ícones.
- `fonte/`: o que se edita.
  - `template.html`: estrutura, textos e estilos do site.
  - `build.py`: dados da profissional (WhatsApp, Instagram, endereço, domínio, depoimentos e fotos) e geração do site.
  - `gerar_imagens.py`: gera a imagem de compartilhamento e os ícones.
  - `fotos/`: fotos já recortadas e os originais.

## Como atualizar

Você precisa do Python 3 com a biblioteca Pillow (`pip install pillow`).

1. Abra `fonte/build.py` e altere as constantes do topo:
   - `WHATSAPP`, `INSTAGRAM` e `ENDERECO`;
   - `DOMINIO`: o endereço final do site, sem barra no fim;
   - `GOOGLE_NEGOCIO`: o link do perfil no Google Meu Negócio. Enquanto estiver vazio, o ícone abre uma busca no Google Maps.
   - `FOTO_CONSULTORIO`: o caminho da foto do consultório, quando ela existir (ex.: `"fotos/consultorio.jpg"`, com até 1000px de largura).
   - `DEPOIMENTOS`: até 3 depoimentos reais e autorizados. Com a lista vazia, a seção não aparece.
2. Para mudar textos, edite `fonte/template.html`.
3. Rode `python3 fonte/build.py`. O site novo é gerado em `site/`.
4. Se trocar a imagem de compartilhamento, aumente `OG_V` no `build.py`, porque o WhatsApp guarda a prévia antiga em cache.

## Publicar na Vercel

O `vercel.json` na raiz manda a Vercel publicar a pasta `site/` sem nenhum build.

1. Importe este repositório na Vercel e mantenha as configurações sugeridas.
2. Depois do primeiro deploy, copie o endereço final, coloque em `DOMINIO` no `build.py` e rode o build de novo. Assim o cartão de compartilhamento do WhatsApp passa a usar a URL certa.
3. Para testar a prévia no WhatsApp, mande o link com `?v=2` (ou outro número) no fim.
