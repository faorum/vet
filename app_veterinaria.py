import streamlit as st
import pandas as pd
from datetime import datetime, date
import urllib.parse
import os

# CONFIGURACIÓN ESTÉTICA
st.set_page_config(page_title="VetClinic San Felipe", layout="wide", page_icon="🐾")

# Estilo personalizado
st.markdown("""
    <style>
    .stButton>button {
        background-color: #007bff;
        color: white;
        border-radius: 10px;
        font-weight: bold;
    }
    .main {
        background-color: #f8f9fa;
    }
    </style>
    """, unsafe_allow_html=True)

DB_FILE = "datos_veterinaria.csv"

def cargar_datos():
    if os.path.exists(DB_FILE):
        try:
            return pd.read_csv(DB_FILE)
        except:
            return pd.DataFrame(columns=["fecha", "nombre", "chip", "raza", "rut", "dueño", "tel", "diag", "proximo"])
    return pd.DataFrame(columns=["fecha", "nombre", "chip", "raza", "rut", "dueño", "tel", "diag", "proximo"])

def guardar_datos(df):
    df.to_csv(DB_FILE, index=False)

if 'df_pacientes' not in st.session_state:
    st.session_state.df_pacientes = cargar_datos()

if 'usuarios' not in st.session_state:
    st.session_state.usuarios = {"admin": "1234", "macarena": "vet2026"}

# --- LOGIN ---
def login():
    st.title("🐾 Gestión Veterinaria")
    if os.path.exists("logo.png"):
        st.image("logo.png", width=200)
    
    col1, _ = st.columns([1, 2])
    with col1:
        usuario = st.text_input("Usuario")
        clave = st.text_input("Contraseña", type="password")
        if st.button("Iniciar Sesión"):
            if usuario in st.session_state.usuarios and st.session_state.usuarios[usuario] == clave:
                st.session_state.logged_in = True
                st.session_state.user_role = "admin" if usuario == "admin" else "user"
                st.rerun()
            else:
                st.error("Acceso denegado")

# --- APP PRINCIPAL ---
def main_app():
    with st.sidebar:
        if os.path.exists("logo.png"):
            st.image("logo.png", use_container_width=True)
        st.title("Dra. Macarena Tapia")
        st.divider()
        menu = ["📝 Nueva Atención", "📂 Historial y Edición", "📅 Agenda de Citas"]
        choice = st.selectbox("Navegación", menu)

    # 1. REGISTRO
    if "Nueva Atención" in choice:
        st.header("🩺 Registro de Nueva Consulta")
        with st.form("registro", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                nombre = st.text_input("Nombre Mascota")
                chip = st.text_input("Microchip / ID")
                raza = st.text_input("Especie / Raza")
            with c2:
                rut = st.text_input("RUT Dueño")
                dueño = st.text_input("Nombre Dueño")
                tel = st.text_input("WhatsApp (ej: 56912345678)")
            
            diag = st.text_area("📋 Diagnóstico")
            proximo = st.date_input("🗓️ Próximo Control", value=date.today())
            
            if st.form_submit_button("GUARDAR FICHA"):
                nueva_fila = pd.DataFrame([{
                    "fecha": date.today().strftime("%Y-%m-%d"), "nombre": nombre, "chip": chip, 
                    "raza": raza, "rut": str(rut), "dueño": dueño, "tel": tel, "diag": diag, 
                    "proximo": proximo.strftime("%Y-%m-%d")
                }])
                st.session_state.df_pacientes = pd.concat([st.session_state.df_pacientes, nueva_fila], ignore_index=True)
                guardar_datos(st.session_state.df_pacientes)
                st.balloons()
                st.success(f"Ficha de {nombre} guardada.")
                
                msg = f"🐾 *VETCLINIC*\nHola {dueño}, diagnóstico de {nombre}: {diag}. Próxima cita: {proximo}"
                st.markdown(f"### [📲 Enviar por WhatsApp](https://wa.me/{tel}?text={urllib.parse.quote(msg)})")

    # 2. HISTORIAL Y EDICIÓN (Corregido)
    elif "Historial" in choice:
        st.header("🔍 Historial Clínico")
        busqueda = st.text_input("Buscar por RUT o Nombre de Mascota")
        
        if busqueda:
            df = st.session_state.df_pacientes
            # Búsqueda corregida:
            mask_rut = df['rut'].astype(str).str.contains(busqueda, na=False)
            mask_nombre = df['nombre'].astype(str).str.contains(busqueda, case=False, na=False)
            resultado = df[mask_rut | mask_nombre]
            
            if not resultado.empty:
                for i, row in resultado.iterrows():
                    with st.expander(f"📄 {row['fecha']} - {row['nombre']} ({row['raza']})"):
                        with st.form(f"edit_{i}"):
                            new_diag = st.text_area("Editar Diagnóstico", value=row['diag'])
                            new_prox = st.date_input("Editar Próxima Cita", value=datetime.strptime(str(row['proximo']), "%Y-%m-%d").date())
                            if st.form_submit_button("Actualizar Registro"):
                                st.session_state.df_pacientes.at[i, 'diag'] = new_diag
                                st.session_state.df_pacientes.at[i, 'proximo'] = new_prox.strftime("%Y-%m-%d")
                                guardar_datos(st.session_state.df_pacientes)
                                st.success("Registro actualizado")
                                st.rerun()
            else:
                st.warning("No se encontraron registros.")

    # 3. AGENDA
    elif "Agenda" in choice:
        st.header("🗓️ Próximos Controles")
        df = st.session_state.df_pacientes
        if not df.empty:
            hoy = date.today().strftime("%Y-%m-%d")
            citas = df[df['proximo'] >= hoy].sort_values(by="proximo")
            st.dataframe(citas[['proximo', 'nombre', 'dueño', 'tel']], use_container_width=True)
        else:
            st.info("No hay citas en agenda.")

if 'logged_in' not in st.session_state:
    login()
else:
    main_app()
