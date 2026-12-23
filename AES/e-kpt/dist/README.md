## Run Instance with Docker

```bash
docker compose up --build
```

Server listened at port 2026:

```bash
nc 127.0.0.1 2026
```

## Run Instance without Docker

```bash
pip install pycryptodome
python3 chall.py
```