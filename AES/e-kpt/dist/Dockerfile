FROM python:3.12-slim

RUN pip install --no-cache-dir pycryptodome

WORKDIR /app
COPY chall.py flag.txt /app/
RUN chmod 444 /app/chall.py /app/flag.txt

ENV PORT=2026 \
    PYTHONUNBUFFERED=1

EXPOSE 2026

USER nobody

CMD ["python", "chall.py"]
