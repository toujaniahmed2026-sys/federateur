FROM python:3.11-slim AS build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.txt
FROM python:3.11-slim
COPY --from=build /install /usr/local
WORKDIR /app
COPY backend backend
RUN useradd -u 10001 -m app && mkdir data && chown app data
ENV HF_HOME=/app/data/.hf
USER 10001
CMD ["uvicorn","backend.app.main:app","--host","0.0.0.0","--port","8000"]
