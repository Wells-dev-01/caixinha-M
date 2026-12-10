from datetime import datetime
from zoneinfo import ZoneInfo

import gspread
import pandas as pd
import streamlit as st
from google.oauth2.service_account import Credentials

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
FUSO = ZoneInfo("America/Sao_Paulo")

st.set_page_config(page_title="Adicionar dados na planilha", page_icon="📝")
st.write(st.secrets)

@st.cache_resource
def conectar():
    """Conecta na planilha usando a conta de serviço guardada em st.secrets."""
    creds = Credentials.from_service_account_info(
        dict(st.secrets["gcp_service_account"]), scopes=SCOPES
    )
    cliente = gspread.authorize(creds)
    planilha = cliente.open_by_key(st.secrets["sheet_id"])
    return planilha.sheet1  # primeira aba; troque por .worksheet("NomeDaAba") se precisar


st.title("📝 Adicionar dados na planilha")

try:
    aba = conectar()
except Exception as e:
    st.error(f"Não consegui conectar na planilha: {e}")
    st.stop()

# Formulário: ajuste os campos conforme as colunas da sua planilha
with st.form("novo_registro", clear_on_submit=True):
    nome = st.text_input("Nome")
    valor = st.number_input("Valor", min_value=0.0, step=1.0, format="%.2f")
    obs = st.text_area("Observação")
    enviar = st.form_submit_button("Adicionar")

if enviar:
    if not nome.strip():
        st.warning("Preencha o nome.")
    else:
        agora = datetime.now(FUSO).strftime("%Y-%m-%d %H:%M:%S")
        # A ordem aqui deve seguir a ordem das colunas da planilha
        aba.append_row([agora, nome.strip(), valor, obs.strip()], value_input_option="USER_ENTERED")
        st.success("Linha adicionada com sucesso! ✅")

# Mostra o conteúdo atual da planilha
st.subheader("Dados atuais")
if st.button("🔄 Atualizar"):
    st.rerun()

valores = aba.get_all_values()
if len(valores) > 1:
    st.dataframe(pd.DataFrame(valores[1:], columns=valores[0]), use_container_width=True)
elif valores:
    st.info("A planilha só tem o cabeçalho por enquanto.")
else:
    st.info("A planilha está vazia.")