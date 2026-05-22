FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    libtesseract-dev

RUN pip install uv

COPY pyproject.toml .

RUN uv pip install --system \
    aio-pika \
    ollama \
    pytesseract \
    pillow

COPY . .

CMD ["python", "-u", "consumer.py"]
