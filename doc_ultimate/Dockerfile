FROM python:3.10-slim

RUN apt-get update && apt-get install -y \
    tesseract-ocr tesseract-ocr-rus tesseract-ocr-ukr tesseract-ocr-eng \
    poppler-utils \
    antiword \
    libtesseract-dev \
    fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "app.py"]
