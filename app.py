"""
Sistema de Caixa – Clínica Odontológica
========================================
Streamlit app  •  SQLite  •  PDF via ReportLab
"""
import streamlit as st
import pandas as pd
from datetime import date, timedelta
import database as db
import pdf_generator as pdf

# ── Configuração da página ─────────────────────────────────────────────────────
st.set_page_config(
    page_title="Caixa Clínica",
    page_icon="🦷",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS customizado ────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #1A3557 0%, #2C6FAC 100%);
        padding: 1.2rem 1.5rem;
        border-radius: 10px;
        color: white;
        margin-bottom: 1rem;
    }
    .main-header h1 { margin: 0; font-size: 1.6rem; }
    .main-header p  { margin: 0; font-size: 0.85rem; opacity: 0.8; }

    .metric-card {
        background: white;
        border-radius: 8px;
        padding: 1rem;
        border-left: 4px solid;
        box-shadow: 0 1px 4px rgba(0,0,0,0.08);
        text-align: center;
    }
    .metric-card.verde  { border-color: #1E7E34; }
    .metric-card.vermelho { border-color: #C0392B; }
    .metric-card.azul   { border-color: #2C6FAC; }
    .metric-label { font-size: 0.72rem; color: #888; text-transform: uppercase;
                    font-weight: 600; letter-spacing: 0.05em; }
    .metric-value { font-size: 1.5rem; font-weight: 700; margin-top: 0.2rem; }
    .verde-text   { color: #1E7E34; }
    .vermelho-text{ color: #C0392B; }
    .azul-text    { color: #2C6FAC; }

    .badge-entrada { background:#D4EDDA; color:#1E7E34; border-radius:4px;
                     padding:2px 8px; font-size:0.78rem; font-weight:600; }
    .badge-saida   { background:#F8D7DA; color:#C0392B; border-radius:4px;
                     padding:2px 8px; font-size:0.78rem; font-weight:600; }
    [data-testid="stMetricValue"] { font-size: 1.2rem !important; }
    div[data-testid="stForm"] { background:#f8fafc; padding:1rem;
                                border-radius:8px; border:1px solid #e3ecf5; }
</style>
""", unsafe_allow_html=True)

# ── Init DB ───────────────────────────────────────────────────────────────────
db.init_db()

# ── Sidebar: configurações ────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🦷 Caixa Clínica")
    st.markdown("---")

    nome_clinica = st.text_input("Nome da clínica",
                                 value="CLÍNICA ODONTOLÓGICA",
                                 help="Aparece no cabeçalho do PDF")

    st.markdown("---")
    st.markdown("**Dentistas cadastradas**")
    dentistas_raw = st.text_area(
        "Uma por linha:",
        value="DRA CAMILA\nDRA JESSICA\nDRA FERNANDA",
        height=100
    )
    DENTISTAS = [d.strip().upper() for d in dentistas_raw.splitlines() if d.strip()]

    st.markdown("---")
    st.markdown("**Especialidades**")
    espec_raw = st.text_area(
        "Uma por linha:",
        value=(
            "Clínico\nOrto\nEstética\nCanal\nExo/Cirurgia\n"
            "Limpeza\nAvaliação\nUrgência\nPrótese\nLASER\nPlano"
        ),
        height=150
    )
    ESPECIALIDADES = [e.strip() for e in espec_raw.splitlines() if e.strip()]

# ── Abas principais ───────────────────────────────────────────────────────────
aba_lanc, aba_dia, aba_hist = st.tabs([
    "➕  Lançamento", "📊  Caixa do Dia", "📅  Histórico"
])

# ═════════════════════════════════════════════════════════════════════════════
# ABA 1 – LANÇAMENTO
# ═════════════════════════════════════════════════════════════════════════════
with aba_lanc:
    st.markdown("""
    <div class="main-header">
        <h1>🦷 Sistema de Caixa</h1>
        <p>Registre entradas e saídas do caixa</p>
    </div>""", unsafe_allow_html=True)

    col_form, col_preview = st.columns([1.1, 1], gap="large")

    with col_form:
        st.subheader("Novo lançamento")

        with st.form("form_lancamento", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                data_mov = st.date_input("📅 Data", value=date.today())
            with c2:
                tipo = st.selectbox("Tipo", ["Entrada", "Saida externa"])

            nome = st.text_input("Nome / Descrição *", placeholder="Ex: MARIA SILVA")

            if tipo == "Entrada":
                c3, c4 = st.columns(2)
                with c3:
                    dentista = st.selectbox("Dentista", [""] + DENTISTAS)
                with c4:
                    especialidade = st.selectbox("Especialidade",
                                                 [""] + ESPECIALIDADES)
            else:
                dentista = ""
                especialidade = ""

            c5, c6 = st.columns(2)
            with c5:
                valor = st.number_input("Valor (R$) *", min_value=0.01,
                                        step=0.01, format="%.2f")
            with c6:
                pagamento = st.selectbox("Forma de pagamento",
                                         ["Pix", "Cartão", "Dinheiro"])

            procedimento = st.text_input(
                "Observação / Procedimento",
                placeholder="Ex: REF AO DIA 01/05, débito, etc."
            )

            enviado = st.form_submit_button("✅ Registrar lançamento",
                                            use_container_width=True,
                                            type="primary")

        if enviado:
            if not nome.strip():
                st.error("Informe o nome / descrição.")
            elif valor <= 0:
                st.error("Informe um valor positivo.")
            else:
                db.inserir(
                    data=str(data_mov),
                    nome=nome,
                    dentista=dentista,
                    especialidade=especialidade,
                    tipo=tipo,
                    valor=valor,
                    pagamento=pagamento,
                    procedimento=procedimento
                )
                icon = "✔️" if tipo == "Entrada" else "💸"
                st.success(
                    f"{icon} Lançamento registrado: **{nome.upper()}** – "
                    f"R$ {valor:,.2f} ({pagamento}) em {data_mov.strftime('%d/%m/%Y')}"
                )
                st.rerun()

    with col_preview:
        st.subheader(f"Lançamentos de hoje ({date.today().strftime('%d/%m/%Y')})")
        df_hoje = db.buscar_por_data(str(date.today()))
        t = db.totais(df_hoje)

        col_e, col_s, col_t = st.columns(3)
        col_e.metric("📥 Entradas", f"R$ {t['entrada']:,.2f}")
        col_s.metric("📤 Saídas",   f"R$ {t['saida']:,.2f}")
        col_t.metric("💰 Saldo",    f"R$ {t['total']:,.2f}",
                     delta=f"{'▲' if t['total']>=0 else '▼'}")

        if df_hoje.empty:
            st.info("Nenhum lançamento hoje ainda.")
        else:
            # Tabela colorida
            def colorir(row):
                cor = "#D4EDDA" if row.tipo == "Entrada" else "#F8D7DA"
                return [f"background-color:{cor}"] * len(row)

            disp = df_hoje[["nome","dentista","especialidade","tipo",
                            "pagamento","valor","procedimento"]].copy()
            disp.columns = ["Nome","Dentista","Especialidade","Tipo",
                            "Pagamento","Valor","Obs"]
            disp["Valor"] = disp["Valor"].apply(lambda v: f"R$ {v:,.2f}")

            st.dataframe(
                disp.style.apply(colorir, axis=1),
                use_container_width=True, height=320,
                hide_index=True
            )

            # Excluir lançamento
            with st.expander("🗑️ Excluir lançamento"):
                ids = df_hoje["id"].tolist()
                nomes = [f"#{r.id} – {r.nome} ({r.pagamento} R$ {r.valor:.2f})"
                         for _, r in df_hoje.iterrows()]
                sel = st.selectbox("Selecione", nomes)
                if st.button("Excluir", type="secondary"):
                    idx = nomes.index(sel)
                    db.deletar(ids[idx])
                    st.success("Excluído.")
                    st.rerun()


# ═════════════════════════════════════════════════════════════════════════════
# ABA 2 – CAIXA DO DIA (fechamento + PDF)
# ═════════════════════════════════════════════════════════════════════════════
with aba_dia:
    st.subheader("📊 Fechamento de Caixa")

    datas_disp = db.datas_com_movimento()
    if not datas_disp:
        st.info("Nenhum dado registrado ainda.")
    else:
        data_sel = st.date_input(
            "Selecione a data",
            value=date.today(),
            key="data_fechamento"
        )
        data_str = str(data_sel)
        df_sel = db.buscar_por_data(data_str)

        if df_sel.empty:
            st.warning(f"Sem lançamentos em {data_sel.strftime('%d/%m/%Y')}.")
        else:
            t = db.totais(df_sel)

            # ── Resumo principal ──────────────────────────────────────────────
            st.markdown(f"### {data_sel.strftime('%d/%m/%Y')} "
                        f"– {len(df_sel)} lançamentos")

            c1, c2, c3 = st.columns(3)
            c1.markdown(f"""<div class="metric-card verde">
                <div class="metric-label">Total Entrada</div>
                <div class="metric-value verde-text">R$ {t['entrada']:,.2f}</div>
            </div>""", unsafe_allow_html=True)
            c2.markdown(f"""<div class="metric-card vermelho">
                <div class="metric-label">Total Saída</div>
                <div class="metric-value vermelho-text">R$ {t['saida']:,.2f}</div>
            </div>""", unsafe_allow_html=True)
            saldo_cls = "verde" if t["total"] >= 0 else "vermelho"
            c3.markdown(f"""<div class="metric-card {saldo_cls}">
                <div class="metric-label">Saldo do Dia</div>
                <div class="metric-value {saldo_cls}-text">R$ {t['total']:,.2f}</div>
            </div>""", unsafe_allow_html=True)

            st.markdown("")

            # ── Breakdown pagamentos ──────────────────────────────────────────
            col_pg, col_sai = st.columns(2)
            with col_pg:
                st.markdown("##### Entradas por pagamento")
                df_pg = pd.DataFrame({
                    "Forma": ["Cartão", "Pix", "Dinheiro"],
                    "Valor": [t["cartao"], t["pix"], t["dinheiro"]]
                })
                df_pg["Valor"] = df_pg["Valor"].apply(lambda v: f"R$ {v:,.2f}")
                st.dataframe(df_pg, use_container_width=True, hide_index=True)

            with col_sai:
                st.markdown("##### Saídas externas por pagamento")
                df_s = pd.DataFrame({
                    "Forma": ["Cartão", "Pix", "Dinheiro"],
                    "Valor": [t["saida_cartao"], t["saida_pix"], t["saida_dinheiro"]]
                })
                df_s["Valor"] = df_s["Valor"].apply(lambda v: f"R$ {v:,.2f}")
                st.dataframe(df_s, use_container_width=True, hide_index=True)

            # ── Tabela completa ───────────────────────────────────────────────
            st.markdown("##### Lançamentos detalhados")
            disp2 = df_sel[["nome","dentista","especialidade","tipo",
                            "pagamento","valor","procedimento"]].copy()
            disp2.columns = ["Nome","Dentista","Especialidade","Tipo",
                             "Pagamento","Valor (R$)","Obs"]
            disp2["Valor (R$)"] = disp2["Valor (R$)"].apply(
                lambda v: f"R$ {v:,.2f}"
            )

            def color_tipo(row):
                if row["Tipo"] == "Entrada":
                    return ["background-color:#D4EDDA"]*len(row)
                return ["background-color:#F8D7DA"]*len(row)

            st.dataframe(
                disp2.style.apply(color_tipo, axis=1),
                use_container_width=True,
                height=min(400, 60 + 35 * len(df_sel)),
                hide_index=True
            )

            # ── Gerar PDF ─────────────────────────────────────────────────────
            st.markdown("---")
            st.markdown("### 📄 Gerar PDF do Fechamento")

            col_btn, col_opt = st.columns([1, 2])
            with col_opt:
                nome_clinica_pdf = st.text_input(
                    "Nome da clínica no PDF",
                    value=nome_clinica,
                    key="nc_pdf"
                )
            with col_btn:
                st.markdown("")
                if st.button("🖨️ Gerar PDF", type="primary",
                             use_container_width=True):
                    with st.spinner("Gerando PDF..."):
                        pdf_bytes = pdf.gerar_pdf(
                            df=df_sel,
                            totais=t,
                            data_str=data_str,
                            nome_clinica=nome_clinica_pdf
                        )
                    nome_arq = f"fechamento_{data_str.replace('-','')}.pdf"
                    st.download_button(
                        label="⬇️ Baixar PDF",
                        data=pdf_bytes,
                        file_name=nome_arq,
                        mime="application/pdf",
                        use_container_width=True,
                        type="secondary"
                    )
                    st.success("PDF pronto para download!")


# ═════════════════════════════════════════════════════════════════════════════
# ABA 3 – HISTÓRICO
# ═════════════════════════════════════════════════════════════════════════════
with aba_hist:
    st.subheader("📅 Histórico de Movimentações")

    col_ini, col_fim = st.columns(2)
    with col_ini:
        inicio = st.date_input("De:", value=date.today().replace(day=1),
                               key="hist_ini")
    with col_fim:
        fim = st.date_input("Até:", value=date.today(), key="hist_fim")

    if inicio > fim:
        st.error("Data inicial deve ser anterior à final.")
    else:
        df_hist = db.buscar_por_periodo(str(inicio), str(fim))

        if df_hist.empty:
            st.info("Nenhum lançamento no período selecionado.")
        else:
            t_hist = db.totais(df_hist)
            st.markdown(f"""
            **{len(df_hist)} lançamentos** de {inicio.strftime('%d/%m/%Y')} a {fim.strftime('%d/%m/%Y')}
            |  📥 Entradas: **R$ {t_hist['entrada']:,.2f}**
            |  📤 Saídas: **R$ {t_hist['saida']:,.2f}**
            |  💰 Saldo: **R$ {t_hist['total']:,.2f}**
            """)

            # Resumo por dia
            st.markdown("##### Resumo por dia")
            resumo = df_hist.groupby(["data","tipo"])["valor"].sum().unstack(fill_value=0)
            if "Entrada" not in resumo:
                resumo["Entrada"] = 0
            if "Saida externa" not in resumo:
                resumo["Saida externa"] = 0
            resumo["Saldo"] = resumo["Entrada"] - resumo["Saida externa"]
            resumo = resumo.reset_index()
            resumo["data"] = pd.to_datetime(resumo["data"]).dt.strftime("%d/%m/%Y")
            resumo.columns = ["Data","Entradas","Saídas","Saldo"]
            for col in ["Entradas","Saídas","Saldo"]:
                resumo[col] = resumo[col].apply(lambda v: f"R$ {v:,.2f}")
            st.dataframe(resumo, use_container_width=True, hide_index=True)

            st.markdown("##### Todos os lançamentos")
            filtro_tipo = st.selectbox("Filtrar por tipo",
                                       ["Todos","Entrada","Saida externa"],
                                       key="hist_tipo")
            filtro_pag  = st.selectbox("Filtrar por pagamento",
                                       ["Todos","Pix","Cartão","Dinheiro"],
                                       key="hist_pag")

            df_view = df_hist.copy()
            if filtro_tipo != "Todos":
                df_view = df_view[df_view.tipo == filtro_tipo]
            if filtro_pag != "Todos":
                df_view = df_view[df_view.pagamento == filtro_pag]

            disp3 = df_view[["data","nome","dentista","especialidade",
                              "tipo","pagamento","valor","procedimento"]].copy()
            disp3.columns = ["Data","Nome","Dentista","Especialidade",
                              "Tipo","Pagamento","Valor","Obs"]
            disp3["Data"]  = pd.to_datetime(disp3["Data"]).dt.strftime("%d/%m/%Y")
            disp3["Valor"] = disp3["Valor"].apply(lambda v: f"R$ {v:,.2f}")

            st.dataframe(disp3, use_container_width=True,
                         height=min(500, 80 + 35 * len(df_view)),
                         hide_index=True)

            # PDF do período
            st.markdown("---")
            if st.button("📄 Gerar PDF do período", type="secondary"):
                with st.spinner("Gerando PDF..."):
                    t_p = db.totais(df_view)
                    pdf_bytes = pdf.gerar_pdf(
                        df=df_view,
                        totais=t_p,
                        data_str=f"{inicio} a {fim}",
                        nome_clinica=nome_clinica
                    )
                nome_arq = f"historico_{inicio}_{fim}.pdf".replace("-","")
                st.download_button(
                    "⬇️ Baixar PDF do período",
                    data=pdf_bytes,
                    file_name=nome_arq,
                    mime="application/pdf"
                )
