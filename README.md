# CFDI Converter - Premium Edition 🚀

Aplicación web desarrollada en **Streamlit** para convertir facturas electrónicas mexicanas (CFDI 4.0) desde archivos **XML** y **PDF** a un formato estructurado de **Excel (.xlsx)**.

Diseñada con una interfaz moderna y optimizada para el procesamiento masivo de documentos, lista para ser desplegada en contenedores.

---

## ✨ Características

- **Interfaz Limpia Premium**: Desarrollada con **Streamlit**, minimalista y sin distracciones.
- **Procesamiento Masivo**: Sube múltiples archivos XML y PDF simultáneamente.
- **Extracción Inteligente**:
  - **XML**: Datos fiscales precisos (CFDI 4.0).
  - **PDF**: Lógica avanzada para extraer tablas de conceptos incluso sin encabezados explícitos.
- **Previsualización en Tiempo Real**: Revisa los datos en una tabla interactiva antes de descargar.
- **Exportación Estructurada**: Genera un archivo Excel con 28 columnas contables estándar.
- **Instalación Ultra-Rápida**: Utiliza **uv** como gestor de paquetes y entorno virtual.

---

## 🛠️ Tecnologías

- **Lenguaje**: Python 3.12+
- **Frontend**: [Streamlit](https://streamlit.io/)
- **Data**: Pandas, openpyxl, lxml
- **PDF Parsing**: pdfplumber
- **Package Manager**: [uv](https://github.com/astral-sh/uv)

---

## 🚀 Ejecución Local

1. **Clona el repositorio**:
   ```bash
   git clone <tu-repo>
   cd pdf-xlsx/app
   ```

2. **Ejecuta con uv**:
   ```bash
   uv run streamlit run main.py
   ```
   La aplicación se abrirá automáticamente en `http://localhost:8501`.

**Alternativa con Docker**:
```bash
docker build -t cfdi-app .
docker run -d -p 8080:8080 cfdi-app
```
Acceder en `http://localhost:8080`.

---

## 🐳 Instrucciones de Despliegue en Dokploy

Esta aplicación está optimizada para desplegarse fácilmente en **Dokploy**.

### 1. Configuración de la Aplicación
Crea una nueva **Application** en Dokploy y conecta tu repositorio Git (GitHub/GitLab/Bitbucket).

### 2. General Settings
- **Build Type**: `Dockerfile`
- **Context Path**: `/app` (MUY IMPORTANTE: El Dockerfile está dentro de la carpeta `app`)
- **Docker Path**: `Dockerfile` (relativo al Context Path)

### 3. Environment Variables
No se requieren variables de entorno obligatorias para el funcionamiento básico.
*(Opcional: Si deseas cambiar configuraciones de Streamlit, puedes usar `STREAMLIT_SERVER_PORT`, etc.)*

### 4. Configuración de Puerto
La aplicación expone internamente el puerto **8080**.
- En la pestaña **Network** (o al crear el servicio), asegura que el **Container Port** sea `8080`.
- El **Published Port** puede ser el que tú elijas (ej. 80, 443 con dominio, o uno aleatorio).

### 5. Deploy
Haz clic en **Deploy**. Dokploy descargará la imagen base ligera, instalará las dependencias con `uv` y levantará el servicio en segundos.

---

## 📂 Estructura del Proyecto

- `app/main.py`: Interfaz de usuario (Streamlit).
- `app/parser.py`: Lógica de extracción de datos (XML/PDF).
- `app/excel_generator.py`: Motor de creación del Excel.
- `app/Dockerfile`: Definición del contenedor de producción.
- `app/pyproject.toml`: Dependencias del proyecto.

---
*Desarrollado para optimizar tus procesos contables.*
