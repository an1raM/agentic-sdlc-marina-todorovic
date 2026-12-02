FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ src/
COPY tests/ tests/
COPY grids/ grids/

ENV PYTHONPATH=/app/src

CMD ["pytest", "tests/", "-v", "--tb=short"]
