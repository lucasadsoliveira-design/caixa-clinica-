import sqlite3
import pandas as pd
from datetime import date, datetime
import os

DB_PATH = os.getenv("DB_PATH", "caixa.db")

def get_conn():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def init_db():
    with get_conn() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS movimentacoes (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            data        TEXT    NOT NULL,
            nome        TEXT    NOT NULL,
            dentista    TEXT,
            especialidade TEXT,
            tipo        TEXT    NOT NULL CHECK(tipo IN ('Entrada','Saida externa')),
            valor       REAL    NOT NULL,
            pagamento   TEXT    NOT NULL,
            procedimento TEXT,
            criado_em   TEXT    DEFAULT (datetime('now','localtime'))
        )
        """)
        conn.commit()

def inserir(data: str, nome: str, dentista: str, especialidade: str,
            tipo: str, valor: float, pagamento: str, procedimento: str):
    with get_conn() as conn:
        conn.execute(
            """INSERT INTO movimentacoes
               (data, nome, dentista, especialidade, tipo, valor, pagamento, procedimento)
               VALUES (?,?,?,?,?,?,?,?)""",
            (data, nome.strip().upper(), dentista, especialidade,
             tipo, valor, pagamento, procedimento)
        )
        conn.commit()

def deletar(id_: int):
    with get_conn() as conn:
        conn.execute("DELETE FROM movimentacoes WHERE id=?", (id_,))
        conn.commit()

def buscar_por_data(data: str) -> pd.DataFrame:
    with get_conn() as conn:
        df = pd.read_sql(
            "SELECT * FROM movimentacoes WHERE data=? ORDER BY id",
            conn, params=(data,)
        )
    return df

def buscar_por_periodo(inicio: str, fim: str) -> pd.DataFrame:
    with get_conn() as conn:
        df = pd.read_sql(
            "SELECT * FROM movimentacoes WHERE data BETWEEN ? AND ? ORDER BY data,id",
            conn, params=(inicio, fim)
        )
    return df

def datas_com_movimento() -> list:
    with get_conn() as conn:
        cur = conn.execute(
            "SELECT DISTINCT data FROM movimentacoes ORDER BY data DESC"
        )
        return [r[0] for r in cur.fetchall()]

def totais(df: pd.DataFrame) -> dict:
    if df.empty:
        return dict(entrada=0, saida=0, total=0,
                    cartao=0, pix=0, dinheiro=0,
                    saida_cartao=0, saida_pix=0, saida_dinheiro=0,
                    saida_externa=0)
    ent = df[df.tipo == "Entrada"]
    sai = df[df.tipo == "Saida externa"]
    return dict(
        entrada      = ent.valor.sum(),
        saida        = sai.valor.sum(),
        total        = ent.valor.sum() - sai.valor.sum(),
        cartao       = ent[ent.pagamento == "Cartão"].valor.sum(),
        pix          = ent[ent.pagamento == "Pix"].valor.sum(),
        dinheiro     = ent[ent.pagamento == "Dinheiro"].valor.sum(),
        saida_cartao = sai[sai.pagamento == "Cartão"].valor.sum(),
        saida_pix    = sai[sai.pagamento == "Pix"].valor.sum(),
        saida_dinheiro = sai[sai.pagamento == "Dinheiro"].valor.sum(),
        saida_externa= sai.valor.sum(),
    )
