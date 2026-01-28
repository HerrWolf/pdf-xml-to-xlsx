import streamlit as st
import pandas as pd
import tempfile
import os
from parser import CFDIParser
from excel_generator import ExcelGenerator

# Configuración de la página
st.set_page_config(
    page_title="CFDI Converter - Premium",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilos CSS personalizados (opcional, para dar look premium)
st.markdown("""
<style>
    .main {
        background-color: #0E1117;
    }
    h1 {
        color: #00ADB5;
    }
    .stButton>button {
        background-color: #00ADB5;
        color: white;
        border-radius: 10px;
    }
    /* Ocultar elementos de Streamlit */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    [data-testid="stToolbar"] {visibility: hidden;}
    .stDeployButton {display:none;}
</style>
""", unsafe_allow_html=True)

def main():
    st.title("📄 PDF/XML to Excel Converter")
    st.markdown("Convierte tus facturas CFDI 4.0 (XML y PDF) a Excel de forma rápida y segura.")

    # Sidebar
    with st.sidebar:
        st.header("Configuración")
        st.info("Sube tus archivos XML o PDF para comenzar.")
        st.markdown("---")

    # Lógica de Negocio
    parser = CFDIParser()
    excel_gen = ExcelGenerator()

    # File Uploader
    uploaded_files = st.file_uploader(
        "Arrastra y suelta tus archivos aquí:", 
        type=['xml', 'pdf'], 
        accept_multiple_files=True
    )

    if uploaded_files:
        all_data = []
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Procesar archivos
        for i, uploaded_file in enumerate(uploaded_files):
            # Guardar temporalmente porque el parser espera un path
            suffix = os.path.splitext(uploaded_file.name)[1]
            try:
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
                    tmp_file.write(uploaded_file.getbuffer())
                    tmp_path = tmp_file.name

                # Procesar según tipo
                if suffix.lower() == '.xml':
                    data = parser.parse_xml(tmp_path)
                    if data:
                        # Añadir nombre de archivo original para referencia
                        for item in data:
                            item['Archivo_Origen'] = uploaded_file.name
                        all_data.extend(data)
                
                elif suffix.lower() == '.pdf':
                    data = parser.parse_pdf(tmp_path)
                    if data:
                        for item in data:
                            item['Archivo_Origen'] = uploaded_file.name
                        all_data.extend(data)
                
                # Cleanup temporal
                os.unlink(tmp_path)
                
                # Actualizar progreso
                progress = (i + 1) / len(uploaded_files)
                progress_bar.progress(progress)
                status_text.text(f"Procesando {uploaded_file.name}...")
                
            except Exception as e:
                st.error(f"Error procesando {uploaded_file.name}: {e}")

        progress_bar.empty()
        status_text.empty()

        if all_data:
            st.success(f"✅ Se procesaron {len(uploaded_files)} archivos. {len(all_data)} registros extraídos.")
            
            # Crear DataFrame para visualización
            df = pd.DataFrame(all_data)
            
            # Mostrar DataFrame
            st.subheader("📊 Previsualización de Datos")
            st.dataframe(df, use_container_width=True)

            # Generar Excel en memoria para descarga
            # Usamos excel_generator pero necesitamos que devuelva el buffer o path
            # Modificamos la estrategia: generar a un temp file y leerlo bytes
            
            with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp_xlsx:
                output_path = tmp_xlsx.name
            
            # Generar excel usando la lógica existente
            success, msg = excel_gen.generate_excel(all_data, output_path)
            
            if success:
                with open(output_path, "rb") as f:
                    file_data = f.read()
                
                st.download_button(
                    label="📥 Descargar Excel",
                    data=file_data,
                    file_name="facturas_convertidas.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
                
                os.unlink(output_path)
            else:
                st.error(f"Error generando Excel: {msg}")

        else:
            st.warning("No se encontraron datos válidos en los archivos subidos.")

if __name__ == "__main__":
    main()
