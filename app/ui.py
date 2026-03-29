import streamlit as st
import requests
import os

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.set_page_config(page_title="LangKit Ticket AI", page_icon="🤖")

st.title("🎫 LangKit: AI Ticket System")
st.markdown("Envía tu consulta y deja que la IA se encargue del resto.")

# Formulario de entrada
with st.form("ticket_form"):
    user_text = st.text_area("Describe tu problema:", placeholder="Ej: No puedo entrar a mi cuenta...")
    submitted = st.form_submit_button("Enviar ticket")

if submitted and user_text:
    with st.spinner("Procesando con IA..."):
        try:
            # Llamamos a tu API de FastAPI
            response = requests.post(f"{BACKEND_URL}/ticket", json={"text": user_text})
            if response.status_code == 200:
                res = response.json()
                data = res["data"]
                
                st.success(f"✅ Ticket #{res['ticket_id']} Creado")
                
                # Mostramos los resultados en columnas
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Categoría", data["category"].upper())
                with col2:
                    st.metric("Prioridad", data["priority"].upper())
                
                st.info(f"**Resumen:** {data['summary']}")
                st.warning(f"**Respuesta Sugerida:** {data['suggested_reply']}")
                
                if data["needs_human_review"]:
                    st.error("⚠️ Este ticket requiere revisión humana.")
            else:
                st.error("Error al procesar el ticket.")
        except Exception as e:
            st.error(f"No se pudo conectar con el servidor: {e}")
