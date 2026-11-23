FROM python:3.11-slim
WORKDIR /app
COPY app.py .
RUN pip install --no-cache-dir flask
EXPOSE 5000
RUN useradd --create-home --uid 10001 appuser
USER appuser
CMD ["python", "app.py"]
