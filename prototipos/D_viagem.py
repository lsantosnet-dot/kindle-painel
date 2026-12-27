#!/usr/bin/env python3
"""Prototipo D: painel atual + contador da viagem + phrasal verb do dia.
Uso: python prototipos/D_viagem.py  -> salva D_viagem.png (clima de exemplo, data de hoje)
"""
import calendar, os, sys
from datetime import date, datetime
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw
from dash_server import (W, H, TZ, CIDADE, DIAS, DIAS_CURTO, MESES, font, txt, text_w,
                         centered, wrap, icon, wmo, feriados, proximo_feriado)

PAD = 56
VIAGEM = ("Fortaleza", date(2027, 1, 21))

# valores copiados do painel publicado em 27/12/2026
CLIMA = {"code": 51, "agora": 31, "max": 36, "min": 23, "chuva": 37,
         "nascer": "05:16", "por": "18:36"}

# (verbo, significado, exemplo, traducao, explicacao) - a versao final precisa de uma lista maior
VERBOS = [
    ("look forward to", "esperar ansiosamente por",
     "I'm looking forward to our trip to Fortaleza.",
     "Mal posso esperar pela nossa viagem a Fortaleza.",
     "Depois dele vem um substantivo ou um verbo com -ing."),
]


def render(now=None):
    now = now or datetime.now(TZ)
    hoje = now.date()
    img = Image.new("L", (W, H), 255)
    d = ImageDraw.Draw(img)

    # --- Data: dia grande a esquerda, semana e mes a direita ---
    d.text((PAD + 190, 140), str(hoje.day), font=font(270, True), fill=0, anchor="mm")
    x = PAD + 430
    txt(d, (x, 62), DIAS[hoje.weekday()].capitalize(), font(64, True))
    txt(d, (x, 146), MESES[hoje.month - 1].capitalize() + " " + str(hoje.year), font(46), fill=70)
    txt(d, (x, 208), "Semana %d  ·  Dia %d do ano" % (
        hoje.isocalendar()[1], hoje.timetuple().tm_yday), font(30), fill=90)
    d.line([PAD, 280, W - PAD, 280], fill=0, width=4)

    # --- Calendario ---
    top, cw, ch = 296, (W - 2 * PAD) // 7, 48
    for i, s in enumerate("DSTQQSS"):
        centered(d, top, s, font(28, True), fill=90, cx=PAD + cw * i + cw // 2)
    fer = feriados(hoje.year)
    for r, sem in enumerate(calendar.Calendar(6).monthdayscalendar(hoje.year, hoje.month)):
        for i, n in enumerate(sem):
            if not n:
                continue
            cx, cy = PAD + cw * i + cw // 2, top + 44 + r * ch
            eh_fer = date(hoje.year, hoje.month, n) in fer
            if n == hoje.day:
                d.rounded_rectangle([cx - 30, cy - 4, cx + 30, cy + 40], 9, fill=0)
                centered(d, cy, str(n), font(32, True), fill=255, cx=cx)
            else:
                centered(d, cy, str(n), font(32, eh_fer), fill=150 if i in (0, 6) else 0, cx=cx)
                if eh_fer:
                    d.ellipse([cx - 4, cy + 37, cx + 4, cy + 45], fill=0)

    # --- Proximo feriado ---
    y = 638
    d.line([PAD, y, W - PAD, y], fill=170, width=2)
    dt, nome = proximo_feriado(hoje)
    falta = (dt - hoje).days
    quando = "hoje!" if falta == 0 else ("amanhã" if falta == 1 else "em %d dias" % falta)
    txt(d, (PAD, y + 16), "Próximo feriado: %s" % nome, font(34, True))
    txt(d, (PAD, y + 60), "%s, %d/%d — %s" % (DIAS_CURTO[dt.weekday()], dt.day, dt.month, quando),
        font(32), fill=40)

    # --- Contador da viagem (faixa preta) ---
    y = 752
    destino, ida = VIAGEM
    n = (ida - hoje).days
    if n >= 0:
        d.rounded_rectangle([PAD, y, W - PAD, y + 130], 16, fill=0)
        txt(d, (PAD + 34, y + 24), "VIAGEM PARA " + destino.upper(), font(40, True), fill=255)
        txt(d, (PAD + 34, y + 80), "%s, %d de %s" % (
            DIAS[ida.weekday()].capitalize(), ida.day, MESES[ida.month - 1]), font(30), fill=200)
        if n == 0:
            d.text((W - PAD - 34, y + 65), "É HOJE!", font=font(62, True), fill=255, anchor="rm")
        else:
            num = str(n)
            d.text((W - PAD - 34, y + 62), num, font=font(100, True), fill=255, anchor="rm")
            wn = text_w(d, num, font(100, True))
            rot = ("falta", "dia") if n == 1 else ("faltam", "dias")
            for k, s in enumerate(rot):
                d.text((W - PAD - 54 - wn, y + 46 + 38 * k), s, font=font(32), fill=200, anchor="rm")

    # --- Clima ---
    y = 896
    desc, kind = wmo(CLIMA["code"])
    icon(d, kind, PAD + 80, y + 85, 110)
    txt(d, (PAD + 190, y + 6), CIDADE, font(28, True), fill=90)
    txt(d, (PAD + 190, y + 42), desc, font(40, True))
    txt(d, (PAD + 190, y + 94), "máx %d°  ·  mín %d°  ·  chuva %d%%" % (
        CLIMA["max"], CLIMA["min"], CLIMA["chuva"]), font(32), fill=40)
    txt(d, (PAD + 190, y + 138), "Nascer do sol %s   ·   Pôr do sol %s" % (
        CLIMA["nascer"], CLIMA["por"]), font(32), fill=40)
    d.text((W - PAD, y + 6), "AGORA", font=font(26, True), fill=90, anchor="ra")
    d.text((W - PAD, y + 32), "%d°" % CLIMA["agora"], font=font(80, True), anchor="ra")

    # --- Phrasal verb do dia ---
    y = 1086
    d.line([PAD, y, W - PAD, y], fill=0, width=4)
    verbo, sig, ex, trad, expl = VERBOS[hoje.toordinal() % len(VERBOS)]
    txt(d, (PAD, y + 16), "PHRASAL VERB DO DIA", font(26, True), fill=90)
    y += 52
    txt(d, (PAD, y), verbo, font(54, True))
    y += 64
    for texto, f, cor, passo in ((sig.capitalize() + ". " + expl, font(30), 40, 38),
                                 ("“%s”" % ex, font(34, True), 0, 44),
                                 (trad, font(28), 90, 36)):
        for ln in wrap(d, texto, f, W - 2 * PAD):
            txt(d, (PAD, y), ln, f, fill=cor)
            y += passo
        y += 4

    # --- Rodape ---
    fy = H - 60
    assert y <= fy, "conteudo passou do rodape: %d" % y
    d.line([PAD, fy, W - PAD, fy], fill=170, width=2)
    txt(d, (PAD, fy + 14), "Última atualização: %s" % now.strftime("%d/%m/%Y %H:%M"), font(26), fill=90)
    return img


if __name__ == "__main__":
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "D_viagem.png")
    render().save(p)
    print("Salvo:", p)
