FROM python:3.11-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY audit_commons ./audit_commons
RUN pip install --no-cache-dir .
RUN useradd --create-home --uid 10001 appuser && mkdir /work && chown appuser:appuser /work
USER appuser
WORKDIR /work
ENTRYPOINT ["audit-commons"]
