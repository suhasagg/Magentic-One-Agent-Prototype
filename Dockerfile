FROM python:3.12-slim
RUN useradd -r -u 10001 app && mkdir /workspace && chown app:app /workspace
WORKDIR /app
COPY pyproject.toml ./
COPY src ./src
RUN pip install --no-cache-dir .
USER 10001
CMD ["uvicorn","magentic.api.main:app","--host=0.0.0.0","--port=8000"]
