FROM python:3.12-slim

WORKDIR /code

# Copia só o requirements primeiro — assim o Docker reaproveita essa camada
# em cache e não reinstala tudo toda vez que você só muda um arquivo .py
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY ./app ./app
COPY ./alembic ./alembic
COPY alembic.ini .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]