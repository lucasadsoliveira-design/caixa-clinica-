"""
Gerador de PDF - Fechamento de Caixa
Clínica Odontológica
"""
import io
from datetime import datetime
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

# ── Paleta ─────────────────────────────────────────────────────────────────────
AZUL_ESCURO  = colors.HexColor("#1A3557")
AZUL_MEDIO   = colors.HexColor("#2C6FAC")
AZUL_CLARO   = colors.HexColor("#D6E4F0")
VERDE        = colors.HexColor("#1E7E34")
VERDE_CLARO  = colors.HexColor("#D4EDDA")
VERMELHO     = colors.HexColor("#C0392B")
VERMELHO_CLARO = colors.HexColor("#F8D7DA")
CINZA_LINHA  = colors.HexColor("#F2F4F5")
CINZA_HEADER = colors.HexColor("#EAF0F6")
BRANCO       = colors.white

def fmt_brl(val: float) -> str:
    return f"R$ {val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def gerar_pdf(df: pd.DataFrame, totais: dict, data_str: str,
              nome_clinica: str = "CLÍNICA ODONTOLÓGICA") -> bytes:
    """Retorna bytes do PDF com o fechamento de caixa."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        leftMargin=1.8*cm, rightMargin=1.8*cm,
        topMargin=1.5*cm, bottomMargin=2*cm
    )

    styles = getSampleStyleSheet()
    W = A4[0] - 3.6*cm   # largura útil

    # ── Estilos ────────────────────────────────────────────────────────────────
    st_clinica = ParagraphStyle("clinica", parent=styles["Normal"],
        fontSize=16, textColor=AZUL_ESCURO, alignment=TA_CENTER,
        fontName="Helvetica-Bold", spaceAfter=2)
    st_titulo = ParagraphStyle("titulo", parent=styles["Normal"],
        fontSize=13, textColor=AZUL_MEDIO, alignment=TA_CENTER,
        fontName="Helvetica-Bold", spaceAfter=2)
    st_data = ParagraphStyle("data", parent=styles["Normal"],
        fontSize=10, textColor=colors.grey, alignment=TA_CENTER,
        spaceAfter=0)
    st_label = ParagraphStyle("label", parent=styles["Normal"],
        fontSize=7.5, textColor=colors.grey, alignment=TA_CENTER,
        fontName="Helvetica")
    st_valor = ParagraphStyle("valor_brl", parent=styles["Normal"],
        fontSize=13, textColor=AZUL_ESCURO, alignment=TA_CENTER,
        fontName="Helvetica-Bold")
    st_valor_verde = ParagraphStyle("val_verde", parent=st_valor,
        textColor=VERDE)
    st_valor_verm  = ParagraphStyle("val_verm", parent=st_valor,
        textColor=VERMELHO)
    st_secao = ParagraphStyle("secao", parent=styles["Normal"],
        fontSize=9, textColor=AZUL_ESCURO, fontName="Helvetica-Bold",
        spaceAfter=2, spaceBefore=8)
    st_obs = ParagraphStyle("obs", parent=styles["Normal"],
        fontSize=7.5, textColor=colors.grey, alignment=TA_CENTER,
        spaceBefore=6)

    story = []

    # ── Cabeçalho ──────────────────────────────────────────────────────────────
    story.append(Paragraph(nome_clinica.upper(), st_clinica))
    story.append(Paragraph("FECHAMENTO DE CAIXA", st_titulo))
    try:
        dt = datetime.strptime(data_str, "%Y-%m-%d")
        data_fmt = dt.strftime("%d/%m/%Y")
        dia_semana = ["Segunda-feira","Terça-feira","Quarta-feira",
                      "Quinta-feira","Sexta-feira","Sábado","Domingo"][dt.weekday()]
        story.append(Paragraph(f"{dia_semana}, {data_fmt}", st_data))
    except Exception:
        story.append(Paragraph(data_str, st_data))
    story.append(Spacer(1, 0.3*cm))
    story.append(HRFlowable(width="100%", thickness=2, color=AZUL_ESCURO))
    story.append(Spacer(1, 0.4*cm))

    # ── Bloco resumo principal ─────────────────────────────────────────────────
    col = W / 3
    resumo_data = [
        [Paragraph("TOTAL ENTRADA", st_label),
         Paragraph("TOTAL SAÍDA", st_label),
         Paragraph("SALDO DO DIA", st_label)],
        [Paragraph(fmt_brl(totais["entrada"]), st_valor_verde),
         Paragraph(fmt_brl(totais["saida"]),   st_valor_verm),
         Paragraph(fmt_brl(totais["total"]),
                   st_valor_verde if totais["total"] >= 0 else st_valor_verm)],
    ]
    ts_resumo = TableStyle([
        ("BACKGROUND", (0,0), (-1,0), AZUL_CLARO),
        ("BACKGROUND", (0,1), (-1,1), BRANCO),
        ("BOX",        (0,0), (-1,-1), 0.5, AZUL_MEDIO),
        ("LINEAFTER",  (0,0), (1,-1), 0.5, AZUL_MEDIO),
        ("VALIGN",     (0,0), (-1,-1), "MIDDLE"),
        ("TOPPADDING", (0,0), (-1,-1), 6),
        ("BOTTOMPADDING",(0,0),(-1,-1),6),
    ])
    story.append(Table(resumo_data, colWidths=[col]*3, style=ts_resumo))
    story.append(Spacer(1, 0.35*cm))

    # ── Breakdown por forma de pagamento (ENTRADAS) ────────────────────────────
    story.append(Paragraph("▸ ENTRADAS POR FORMA DE PAGAMENTO", st_secao))
    c4 = W / 4
    pg_data = [
        [Paragraph("CARTÃO", st_label),
         Paragraph("PIX",    st_label),
         Paragraph("DINHEIRO", st_label),
         Paragraph("SUBTOTAL", st_label)],
        [Paragraph(fmt_brl(totais["cartao"]),   st_valor),
         Paragraph(fmt_brl(totais["pix"]),      st_valor),
         Paragraph(fmt_brl(totais["dinheiro"]), st_valor),
         Paragraph(fmt_brl(totais["entrada"]),  st_valor_verde)],
    ]
    ts_pg = TableStyle([
        ("BACKGROUND",    (0,0), (-1,0), CINZA_HEADER),
        ("BOX",           (0,0), (-1,-1), 0.5, AZUL_MEDIO),
        ("LINEAFTER",     (0,0), (2,-1),  0.5, colors.HexColor("#BFC9CA")),
        ("BACKGROUND",    (3,1), (3,1),   VERDE_CLARO),
        ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
        ("TOPPADDING",    (0,0), (-1,-1), 6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
    ])
    story.append(Table(pg_data, colWidths=[c4]*4, style=ts_pg))
    story.append(Spacer(1, 0.35*cm))

    # ── Breakdown saídas externas ──────────────────────────────────────────────
    story.append(Paragraph("▸ SAÍDAS EXTERNAS POR FORMA DE PAGAMENTO", st_secao))
    saida_data = [
        [Paragraph("CARTÃO", st_label),
         Paragraph("PIX",    st_label),
         Paragraph("DINHEIRO", st_label),
         Paragraph("SUBTOTAL SAÍDA", st_label)],
        [Paragraph(fmt_brl(totais["saida_cartao"]),   st_valor),
         Paragraph(fmt_brl(totais["saida_pix"]),      st_valor),
         Paragraph(fmt_brl(totais["saida_dinheiro"]), st_valor),
         Paragraph(fmt_brl(totais["saida_externa"]),  st_valor_verm)],
    ]
    ts_saida = TableStyle([
        ("BACKGROUND",    (0,0), (-1,0), CINZA_HEADER),
        ("BOX",           (0,0), (-1,-1), 0.5, AZUL_MEDIO),
        ("LINEAFTER",     (0,0), (2,-1),  0.5, colors.HexColor("#BFC9CA")),
        ("BACKGROUND",    (3,1), (3,1),   VERMELHO_CLARO),
        ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
        ("TOPPADDING",    (0,0), (-1,-1), 6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
    ])
    story.append(Table(saida_data, colWidths=[c4]*4, style=ts_saida))
    story.append(Spacer(1, 0.45*cm))

    # ── Tabela de lançamentos ──────────────────────────────────────────────────
    story.append(HRFlowable(width="100%", thickness=1, color=AZUL_CLARO))
    story.append(Spacer(1, 0.2*cm))
    story.append(Paragraph("▸ LANÇAMENTOS DO DIA", st_secao))

    # Cabeçalho da tabela
    COLS = ["NOME / DESCRIÇÃO", "DENTISTA", "ESPECIALIDADE",
            "TIPO", "F.PAGAMENTO", "VALOR"]
    cw = [W*0.28, W*0.14, W*0.15, W*0.12, W*0.13, W*0.18]

    header_row = [
        Paragraph(c, ParagraphStyle("th", fontName="Helvetica-Bold",
                                    fontSize=7.5, textColor=BRANCO,
                                    alignment=TA_CENTER))
        for c in COLS
    ]
    rows = [header_row]

    st_cell = ParagraphStyle("cell", fontSize=7.5, alignment=TA_LEFT,
                              leading=9)
    st_cell_c = ParagraphStyle("cellc", fontSize=7.5, alignment=TA_CENTER,
                               leading=9)
    st_val_e = ParagraphStyle("vale", fontSize=7.5, alignment=TA_RIGHT,
                              fontName="Helvetica-Bold",
                              textColor=VERDE, leading=9)
    st_val_s = ParagraphStyle("vals", fontSize=7.5, alignment=TA_RIGHT,
                              fontName="Helvetica-Bold",
                              textColor=VERMELHO, leading=9)

    entradas = df[df.tipo == "Entrada"]
    saidas   = df[df.tipo == "Saida externa"]

    def make_row(r, bg):
        is_ent = r.tipo == "Entrada"
        vst = st_val_e if is_ent else st_val_s
        row = [
            Paragraph(str(r.nome),                st_cell),
            Paragraph(str(r.dentista or ""),      st_cell_c),
            Paragraph(str(r.especialidade or ""), st_cell_c),
            Paragraph("✔ Entrada" if is_ent else "✖ Saída", st_cell_c),
            Paragraph(str(r.pagamento),           st_cell_c),
            Paragraph(fmt_brl(r.valor),           vst),
        ]
        return row

    for i, (_, r) in enumerate(df.iterrows()):
        bg = CINZA_LINHA if i % 2 == 0 else BRANCO
        rows.append(make_row(r, bg))

    # Linha de totais
    rows.append([
        Paragraph("TOTAL", ParagraphStyle("tot", fontName="Helvetica-Bold",
                                          fontSize=8, alignment=TA_RIGHT)),
        Paragraph("", st_cell_c),
        Paragraph("", st_cell_c),
        Paragraph(f"↑ {len(entradas)}  ↓ {len(saidas)}",
                  ParagraphStyle("cnt", fontSize=7.5, alignment=TA_CENTER,
                                 textColor=colors.grey)),
        Paragraph("", st_cell_c),
        Paragraph(fmt_brl(totais["total"]),
                  ParagraphStyle("tot_val", fontName="Helvetica-Bold",
                                 fontSize=9, alignment=TA_RIGHT,
                                 textColor=VERDE if totais["total"]>=0 else VERMELHO)),
    ])

    ts_tab = TableStyle([
        # Header
        ("BACKGROUND",    (0,0),  (-1,0),  AZUL_ESCURO),
        ("TEXTCOLOR",     (0,0),  (-1,0),  BRANCO),
        # Linhas alternadas
        *[("BACKGROUND", (0,i), (-1,i), CINZA_LINHA)
          for i in range(1, len(rows)-1, 2)],
        # Última linha (totais)
        ("BACKGROUND",    (0,-1), (-1,-1), AZUL_CLARO),
        ("LINEABOVE",     (0,-1), (-1,-1), 1, AZUL_MEDIO),
        # Grid
        ("GRID",          (0,0),  (-1,-2), 0.25, colors.HexColor("#D5D8DC")),
        ("BOX",           (0,0),  (-1,-1), 0.75, AZUL_ESCURO),
        # Padding
        ("TOPPADDING",    (0,0),  (-1,-1), 3),
        ("BOTTOMPADDING", (0,0),  (-1,-1), 3),
        ("LEFTPADDING",   (0,0),  (-1,-1), 4),
        ("RIGHTPADDING",  (0,0),  (-1,-1), 4),
        ("VALIGN",        (0,0),  (-1,-1), "MIDDLE"),
    ])

    story.append(Table(rows, colWidths=cw, style=ts_tab, repeatRows=1))

    # ── Observações dos lançamentos ────────────────────────────────────────────
    obs_rows = df[df.procedimento.notna() & (df.procedimento != "")]
    if not obs_rows.empty:
        story.append(Spacer(1, 0.3*cm))
        story.append(Paragraph("▸ OBSERVAÇÕES", st_secao))
        for _, r in obs_rows.iterrows():
            story.append(Paragraph(
                f"• <b>{r.nome}</b>: {r.procedimento}",
                ParagraphStyle("obs_item", fontSize=7.5, leading=10,
                               leftIndent=8)
            ))

    # ── Rodapé ─────────────────────────────────────────────────────────────────
    story.append(Spacer(1, 0.5*cm))
    story.append(HRFlowable(width="100%", thickness=0.5, color=AZUL_CLARO))
    hora = datetime.now().strftime("%d/%m/%Y %H:%M")
    story.append(Paragraph(
        f"Documento gerado em {hora}  •  Sistema de Caixa",
        st_obs
    ))

    doc.build(story)
    return buf.getvalue()
