FROM python:3.9-slim

WORKDIR /app

# Installiere notwendige Pakete
RUN pip install streamlit pandas yfinance plotly

# Kopiere die App
COPY app.py .

# Port freigeben
EXPOSE 8501

# Startbefehl
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0"]
