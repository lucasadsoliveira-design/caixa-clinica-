# 🦷 Sistema de Caixa – Clínica Odontológica

Aplicação Streamlit + SQLite para controle de caixa com geração de PDF.

---

## Estrutura

```
caixa_clinica/
├── app.py               # Interface principal (Streamlit)
├── database.py          # Operações SQLite
├── pdf_generator.py     # Geração de PDF (ReportLab)
├── importar_excel.py    # Importação do Excel legado
├── requirements.txt
└── README.md
```

---

## Rodando localmente

```bash
# 1. Crie um ambiente virtual
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate

# 2. Instale as dependências
pip install -r requirements.txt

# 3. (Opcional) Importe o Excel existente
python importar_excel.py 05_CAIXA_MAIO_2026.xlsx

# 4. Inicie a aplicação
streamlit run app.py
```

---

## ☁️ Hospedagem em Nuvem

### Opção 1 – Streamlit Cloud (RECOMENDADO — gratuito)

> Ideal para uso da clínica: zero custo, deploy em 2 min, URL pública.

1. Suba o projeto para um repositório GitHub (privado ou público)
2. Acesse [share.streamlit.io](https://share.streamlit.io)
3. Conecte o repo → escolha `app.py` → **Deploy**

**Banco de dados:** O SQLite é temporário no Streamlit Cloud (reinicia a cada
deploy). Para persistência, adicione o **Streamlit Community Cloud Secrets** +
use PostgreSQL gratuito do [Supabase](https://supabase.com) ou
[Neon](https://neon.tech).

---

### Opção 2 – Railway (persistência garantida, ~$5/mês)

```bash
# Instale a CLI
npm i -g @railway/cli
railway login
railway init
railway up
```

Adicione a variável de ambiente `DB_PATH=/data/caixa.db` e monte um volume
em `/data` para persistência do SQLite.

---

### Opção 3 – Render (gratuito com limitações)

1. Crie um Web Service no [render.com](https://render.com)
2. Build Command: `pip install -r requirements.txt`
3. Start Command: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`

---

### Opção 4 – VPS (controle total)

```bash
# Em qualquer VPS Ubuntu
apt install python3-pip nginx -y
pip install -r requirements.txt
streamlit run app.py --server.port 8501 &
# Configure nginx como proxy reverso
```

---

## Funcionalidades

| Recurso | Descrição |
|---|---|
| ➕ Lançamentos | Registra entradas (pacientes) e saídas externas por data |
| 📊 Fechamento | Totais do dia por forma de pagamento, saldo |
| 📄 PDF | Relatório profissional com logo, tabela e resumo |
| 📅 Histórico | Consulta por período com filtros |
| 🗑️ Exclusão | Remove lançamentos errados |
| ⚙️ Configuração | Dentistas e especialidades editáveis na sidebar |

---

## Importando dados do Excel

```bash
python importar_excel.py "05_CAIXA_MAIO_2026.xlsx"
```

O script lê a aba **Caixa**, detecta automaticamente as colunas e importa
todos os lançamentos válidos para o banco SQLite.
