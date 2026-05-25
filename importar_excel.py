"""
importar_excel.py
──────────────────────────────────────────────────────────────────
Importa a planilha 05_CAIXA_MAIO_2026.xlsx para o banco SQLite.
Execute uma única vez:
    python importar_excel.py caminho/para/05_CAIXA_MAIO_2026.xlsx
"""
import sys
import re
import pandas as pd
import database as db

def limpar_valor(v) -> float:
    if pd.isna(v):
        return 0.0
    s = str(v).strip()
    # Remove 'R$', espaços, pontos de milhar; troca vírgula por ponto
    s = re.sub(r"[R$\s]", "", s)
    s = s.replace(".", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return 0.0

def importar(caminho: str):
    db.init_db()
    print(f"Lendo: {caminho}")
    df = pd.read_excel(caminho, sheet_name="Caixa", header=None)

    # Localiza a linha de cabeçalho (onde DIA aparece)
    header_idx = None
    for i, row in df.iterrows():
        if "MOVIMENTAÇÃO" in [str(c).strip().upper() for c in row.values]:
            header_idx = i
            break

    if header_idx is None:
        print("Cabeçalho não encontrado – verificando estrutura...")
        print(df.head(10))
        sys.exit(1)

    df.columns = [str(c).strip() for c in df.iloc[header_idx]]
    df = df.iloc[header_idx+1:].reset_index(drop=True)

    # Renomeia colunas relevantes
    # Colunas: NOME, DENTISTA, Especialidades, MOVIMENTAÇÃO, DIA, Valor, Forma de pagamento, Procedimento
    col_map = {}
    for c in df.columns:
        cu = c.strip().upper()
        if "NOME" in cu:              col_map[c] = "nome"
        elif "DENTISTA" in cu:        col_map[c] = "dentista"
        elif "ESPEC" in cu:           col_map[c] = "especialidade"
        elif "MOVIMENTA" in cu:       col_map[c] = "tipo"
        elif cu == "DIA":             col_map[c] = "dia"
        elif "VALOR" in cu:           col_map[c] = "valor"
        elif "FORMA" in cu or "PAGAMENTO" in cu: col_map[c] = "pagamento"
        elif "PROCED" in cu:          col_map[c] = "procedimento"
    df = df.rename(columns=col_map)

    # Determina o mês/ano a partir do nome do arquivo
    import os, re as r2
    base = os.path.basename(caminho)
    m = r2.search(r'(\d{2})_.*?(\d{4})', base)
    mes, ano = (int(m.group(1)), int(m.group(2))) if m else (5, 2026)

    ok = erros = 0
    for _, row in df.iterrows():
        nome = str(row.get("nome", "")).strip()
        tipo = str(row.get("tipo", "")).strip()
        if not nome or nome in ("-", "--", "nan", "NOME"):
            continue
        if tipo not in ("Entrada", "Saida externa"):
            continue

        try:
            dia = int(float(str(row.get("dia","1")).replace(",",".")))
        except Exception:
            dia = 1

        valor = limpar_valor(row.get("valor", 0))
        if valor <= 0:
            continue

        pag = str(row.get("pagamento","")).strip()
        pag_map = {"cartão":"Cartão","cartao":"Cartão",
                   "pix":"Pix","dinheiro":"Dinheiro"}
        pag = pag_map.get(pag.lower(), pag if pag else "Pix")

        data_str = f"{ano:04d}-{mes:02d}-{dia:02d}"

        try:
            db.inserir(
                data=data_str,
                nome=nome,
                dentista=str(row.get("dentista","")).strip() or "",
                especialidade=str(row.get("especialidade","")).strip() or "",
                tipo=tipo,
                valor=valor,
                pagamento=pag,
                procedimento=str(row.get("procedimento","")).strip() or "",
            )
            ok += 1
        except Exception as e:
            erros += 1
            print(f"  ERRO linha {_}: {e}")

    print(f"\n✅ Importados: {ok}  |  ❌ Erros: {erros}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python importar_excel.py caminho/para/planilha.xlsx")
        sys.exit(1)
    importar(sys.argv[1])
