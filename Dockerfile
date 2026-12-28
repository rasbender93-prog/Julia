FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 JARVIS_HOST=0.0.0.0 JARVIS_PORT=8765 JARVIS_DEPLOYMENT_MODE=cloud JARVIS_VPN_REQUIRED=true
WORKDIR /app
COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd --create-home --uid 10001 jarvis && mkdir -p /data && chown -R jarvis:jarvis /app /data
ENV JARVIS_DB=/data/jarvis.db
USER jarvis
EXPOSE 8765
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8765/health', timeout=3)" || exit 1
CMD ["uvicorn", "jarvis.main:app", "--host", "0.0.0.0", "--port", "8765"]
