#!/usr/bin/env python3
"""Gera offers.json + sitemap.xml do site Achadinhos da Pia.

Como atualizar as ofertas do dia:
1. Edite a lista OFERTAS abaixo (preço final, janela, link de afiliado verificado).
2. Rode: python3 gerar.py
3. Publique offers.json e sitemap.xml no repositório (commit).

O index.html lê offers.json em tempo real — não precisa mexer no HTML.
Preços devem ser reconfirmados no anúncio Shopee antes de publicar.
Nunca prometa entrega antes do Natal fora da janela real do anúncio.
"""
import json
import re
from datetime import date, timedelta

OFERTAS = [
    # id, nome, desc, preco, precoDe, nota, avaliacoes, entrega, frete, link, img, categoria, blog, cesta
    ("saca-rolhas", "Kit saca-rolhas elétrico 5 peças", "Tira a rolha em segundos apertando o botão, sem esforço. Kit com cortador de alumínio, aerador e rolha a vácuo. Pilhas AA não incluídas.", 39.99, 99.00, 4.9, "1,1 mil avaliações", "26–28/dez", "frete grátis com cupom", "https://s.shopee.com.br/6AnVpgErMA", "img/saca-rolhas.jpg", "cozinha", None, False),
    ("banquetas-fibra", "Kit 3 banquetas de fibra p/ balcão", "Junco sintético preto com encosto trançado e assento estofado. O kit da nossa maior venda.", 284.21, 351.95, 4.8, "2,5 mil avaliações", "28/dez–7/jan", "frete R$ 45,86 (cupom em compras ≥ R$ 200)", "https://s.shopee.com.br/7VIv4UOUyr", "img/banquetas-fibra.jpg", "cozinha", "https://achadinhosdapia.blogspot.com/2026/12/banquetas-fibra-cozinha-shopee-vale-pena.html", False),
    ("pote-dosador", "Pote hermético dosador 2,5L", "Despeja arroz e mantimentos direto no copo medidor, sem derramar.", 17.88, 29.00, 4.9, "55,1 mil avaliações · 100 mil+ vendidos", "26–30/dez", "frete grátis com cupom", "https://s.shopee.com.br/9V3wSnzgBD", "img/pote-dosador.jpg", "organizacao", "https://achadinhosdapia.blogspot.com/2026/12/pote-dosador-25l-shopee-vale-pena.html", False),
    ("processador", "Processador manual de cordinha 500ml", "Tritura alho, cebola e temperos puxando a cordinha, sem eletricidade.", 24.47, None, 4.9, "17,4 mil avaliações", "26–28/dez", "cupom da loja + frete grátis", "https://s.shopee.com.br/5VXnhQsy7c", "img/processador.jpg", "cozinha", "https://achadinhosdapia.blogspot.com/2026/12/processador-manual-shopee-vale-pena.html", True),
    ("descascador", "Descascador de legumes 3 em 1", "Descasca, tira fatias e faz julienne sem trocar de utensílio.", 13.98, 30.00, 4.7, "5,6 mil avaliações", "26–28/dez", "frete grátis com cupom", "https://s.shopee.com.br/7VIs56lM3w", "img/descascador.jpg", "cozinha", None, True),
    ("afiador", "Afiador de facas 3 posições", "Afia, restaura e pole a faca em 3 posições, sem pedra de amolar.", 15.99, 29.94, 4.8, "43,7 mil avaliações", "26–28/dez", "frete grátis com cupom", "https://s.shopee.com.br/7KzRsnlzOv", "img/afiador.jpg", "cozinha", None, True),
    ("fatiador", "Fatiador de legumes 16 em 1", "Corta, rala e fatia em segundos. O queridinho da cozinha prática.", 39.99, 89.00, 4.8, "64,3 mil avaliações", "26–28/dez", "frete grátis com cupom (Kit16; Kit6 R$ 29,99 em oferta relâmpago hoje)", "https://s.shopee.com.br/40izvcArPj", "img/fatiador.jpg", "cozinha", "https://achadinhosdapia.blogspot.com/2026/12/fatiador-16-em-1-da-shopee-vale-pena.html", False),
    ("escorredor", "Escorredor de pia retrátil ajustável", "Encaixa sobre a pia, escorre louça e legumes sem ocupar bancada.", 15.88, 50.00, 4.9, "6,7 mil avaliações", "26–28/dez", "total a partir de R$ 20,95 sozinho · frete grátis em compras a partir de R$ 80", "https://s.shopee.com.br/7pviTik5O2", "img/escorredor.jpg", "organizacao", None, True),
    ("liquidificador", "Mini liquidificador portátil USB", "Shake e vitamina em 30 segundos, recarregável. Cor aleatória no menor preço.", 23.88, 47.79, 4.7, "45,7 mil avaliações · 80 mil+ vendidos", "26–28/dez", "frete grátis com cupom", "https://s.shopee.com.br/6AnUVb2c1D", "img/liquidificador.jpg", "cozinha", None, False),
    ("umidificador", "Mini umidificador Egg USB", "Ar mais agradável no quarto ou escritório, com LED. O mais avaliado da lista.", 17.99, 27.98, 4.8, "203,9 mil avaliações", "26–28/dez", "frete grátis com cupom", "https://s.shopee.com.br/6L6uhu1ygC", "img/umidificador.jpg", "beleza", "https://achadinhosdapia.blogspot.com/2026/12/umidificador-egg-da-shopee-vale-pena.html", False),
    ("vela", "Vela aromática perfumada", "Presente barato com cara de caro: cheirinho de casa arrumada, com tampa de madeira.", 26.80, 59.90, 4.8, "24,9 mil avaliações", "26–29/dez", "frete grátis com cupom (100g)", "https://s.shopee.com.br/6VQKuD1LLF", "img/vela.jpg", "natal", "https://achadinhosdapia.blogspot.com/2026/12/vela-aromatica-shopee-vale-pena.html", False),
    ("mini-arvore", "Mini árvore de Natal LED kit 3", "O item mais clicado pelos leitores do blog. Pilhas não incluídas.", 32.90, 60.90, 4.8, "2,4 mil avaliações · 6 mil+ vendidos", "26–28/dez", "frete grátis com cupom", "https://s.shopee.com.br/3B9sw6qoWU", "img/mini-arvore.jpg", "natal", "https://achadinhosdapia.blogspot.com/2026/12/mini-arvore-natal-led-kit3-shopee-vale-pena.html", False),
]

CAMPOS = ["id", "nome", "desc", "preco", "precoDe", "nota", "avaliacoes", "entrega", "frete", "link", "img", "categoria", "blog", "cesta"]
PAGINAS = ["", "jogo.html", "sobre.html", "contato.html", "politica-de-privacidade.html", "termos-de-uso.html"]

# Frete cobrado na compra avulsa (BRL). Padrão 0 = frete grátis com cupom ativo
# no anúncio. Escorredor: frete grátis só em compras >= R$ 80; avulso = R$ 5,07
# (total a partir de R$ 20,95 sobre o preço de R$ 15,88).
FRETE_VALOR = {"escorredor": 5.07}

SITE = "https://achadinhosdapia.github.io"
MARCA_INICIO = "<!--JSONLD-OFERTAS:INICIO-->"
MARCA_FIM = "<!--JSONLD-OFERTAS:FIM-->"


def jsonld_ofertas(hoje):
    """ItemList/Product/Offer válido p/ rich results (Merchant listing).

    Sem aggregateRating/review: as notas exibidas na página são do anúncio
    Shopee, não avaliações coletadas neste site — marcar como review nosso
    invalida o snippet (Search Console 19/12/2026). Produto sem imagem
    fica fora do JSON-LD (image é obrigatório p/ Merchant listing).
    """
    validade = (date.fromisoformat(hoje) + timedelta(days=7)).isoformat()
    itens = []
    for o in (dict(zip(CAMPOS, x)) for x in OFERTAS):
        if not o["img"]:
            continue
        itens.append({
            "@type": "ListItem",
            "position": len(itens) + 1,
            "item": {
                "@type": "Product",
                "name": o["nome"],
                "description": o["desc"],
                "image": f"{SITE}/{o['img']}",
                "sku": o["id"],
                "offers": {
                    "@type": "Offer",
                    "url": o["link"],
                    "priceCurrency": "BRL",
                    "price": o["preco"],
                    "priceValidUntil": validade,
                    "availability": "https://schema.org/InStock",
                    "itemCondition": "https://schema.org/NewCondition",
                    "shippingDetails": {
                        "@type": "OfferShippingDetails",
                        "shippingRate": {
                            "@type": "MonetaryAmount",
                            "value": FRETE_VALOR.get(o["id"], 0),
                            "currency": "BRL",
                        },
                        "shippingDestination": {
                            "@type": "DefinedRegion",
                            "addressCountry": "BR",
                        },
                    },
                    "hasMerchantReturnPolicy": {
                        "@type": "MerchantReturnPolicy",
                        "applicableCountry": "BR",
                        "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow",
                        "merchantReturnDays": 7,
                    },
                },
            },
        })
    dados = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "Ofertas do dia Achadinhos da Pia",
        "numberOfItems": len(itens),
        "itemListElement": itens,
    }
    return '<script type="application/ld+json">' + json.dumps(dados, ensure_ascii=False) + "</script>"


def atualizar_index(hoje):
    """Regrava o bloco JSON-LD de ofertas no index.html (sobrevive à rotina diária)."""
    with open("index.html", encoding="utf-8") as f:
        html = f.read()
    bloco = MARCA_INICIO + jsonld_ofertas(hoje) + MARCA_FIM
    if MARCA_INICIO in html and MARCA_FIM in html:
        html = re.sub(re.escape(MARCA_INICIO) + ".*?" + re.escape(MARCA_FIM), bloco, html, flags=re.S)
    else:
        html, n = re.subn(
            r'<script type="application/ld\+json">\{[^<]*"ItemList"[^<]*</script>', bloco, html, count=1)
        if n == 0:
            raise SystemExit("Bloco JSON-LD ItemList não encontrado no index.html.")
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)


def main():
    hoje = date.today().isoformat()
    dados = {
        "atualizadoEm": hoje,
        "nota": f"Preços finais reconfirmados em {hoje}. Reconfirme no anúncio antes de reutilizar.",
        "ofertas": [dict(zip(CAMPOS, o)) for o in OFERTAS],
    }
    with open("offers.json", "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)
    urls = "\n".join(
        f"  <url><loc>https://achadinhosdapia.github.io/{p}</loc><lastmod>{hoje}</lastmod></url>"
        for p in PAGINAS
    )
    with open("sitemap.xml", "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "\n</urlset>\n")
    atualizar_index(hoje)
    print(f"offers.json ({len(OFERTAS)} ofertas), sitemap.xml e JSON-LD do index.html gerados para {hoje}.")


if __name__ == "__main__":
    main()
