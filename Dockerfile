# Usar la imagen oficial de Python con uv
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

# Directorio de trabajo
WORKDIR /app

# Copiar el archivo de configuración del proyecto
COPY pyproject.toml ./

# Instalar dependencias usando uv
RUN uv sync --no-cache

# Copiar el resto de la aplicación
COPY . .

# Exponer el puerto
EXPOSE 8080

# Comando para iniciar la aplicación Streamlit
# Usamos 'uv run' para asegurar que se usa el entorno virtual creado
CMD ["uv", "run", "streamlit", "run", "main.py", "--server.port=8080", "--server.address=0.0.0.0"]
