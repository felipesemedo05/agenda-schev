import streamlit as st
import pandas as pd
from datetime import datetime
import os

ARQUIVO = "compromissos.csv"

# =============================
# Funções auxiliares
# =============================
def carregar_dados():
    if os.path.exists(ARQUIVO):
        return pd.read_csv(ARQUIVO, parse_dates=["data_hora"])
    else:
        return pd.DataFrame(columns=["descricao", "data_hora", "status"])

def salvar_dados(df):
    df.to_csv(ARQUIVO, index=False)

# =============================
# App
# =============================
st.set_page_config(page_title="Nois que manda", layout="centered")
st.title("📅 ZUSFLEE")

df = carregar_dados()

# =============================
# Formulário de novo compromisso
# =============================
st.subheader("➕ Novo compromisso")

with st.form("novo_compromisso"):
    descricao = st.text_input("O que foi combinado?")
    data = st.date_input("Data")
    hora = st.time_input("Hora")
    salvar = st.form_submit_button("Salvar compromisso")

    if salvar:
        if descricao.strip() == "":
            st.warning("Descreva o compromisso.")
        else:
            data_hora = datetime.combine(data, hora)
            novo = pd.DataFrame([{
                "descricao": descricao,
                "data_hora": data_hora,
                "status": "Pendente"
            }])
            df = pd.concat([df, novo], ignore_index=True)
            salvar_dados(df)
            st.success("Compromisso salvo!")
            st.rerun()

# =============================
# Lista de compromissos
# =============================
st.subheader("📋 Compromissos")

if df.empty:
    st.info("Nenhum compromisso marcado ainda.")
else:
    agora = datetime.now()

    for i, row in df.iterrows():
        atrasado = row["data_hora"] < agora and row["status"] == "Pendente"

        with st.container(border=True):
            st.markdown(f"**{row['descricao']}**")
            st.write(f"🕒 {row['data_hora'].strftime('%d/%m/%Y %H:%M')}")

            if atrasado:
                st.error("⚠️ Compromisso atrasado!")

            col1, col2 = st.columns(2)

            if col1.button("✅ Concluído", key=f"ok_{i}"):
                df.at[i, "status"] = "Concluído"
                salvar_dados(df)
                st.rerun()

            if col2.button("❌ Cancelar", key=f"del_{i}"):
                df = df.drop(i)
                salvar_dados(df)
                st.rerun()
