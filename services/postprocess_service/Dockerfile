FROM python:3.10-slim

WORKDIR /worker

COPY ../../requirements.txt ./requirements.txt
RUN pip install --no-cache-dir aio-pika==9.4.2

COPY app.py ./app.py

CMD ["python", "app.py"]
