FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir azure-identity azure-storage-blob

COPY . .

CMD ["python", "run.py"]