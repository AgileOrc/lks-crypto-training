from pwn import *

context.log_level = "info"
host = b"103.152.242.90"
port = 6969
io = remote(host, port)

io.recvuntil(b"Active Case Seed: ")

CASE_ID = io.recvline().rstrip(b"\r\n")
print(f"[*] CASE_ID = {CASE_ID!r} (len={len(CASE_ID)})")

H = b"BOX:" + CASE_ID + b"|OPEN:"
S = b"|ITEM:P250|TIER:BLUE"
H_LEN = len(H)
print(f"[*] H_LEN = {H_LEN}")

def enc(tag: bytes) -> bytes:
    io.sendlineafter(b">> ", b"1")
    io.sendlineafter(b"Player Tag (hex): ", tag.hex().encode())
    io.recvuntil(b"Drop Ticket: ")
    return bytes.fromhex(io.recvline().strip().decode())

def blk(ticket: bytes, idx: int) -> bytes:
    return ticket[idx * 16:(idx + 1) * 16]

# 1. Prefix (header + padding A)
t_pref = enc(b"A" * 64)
N = (H_LEN + 15) // 16
prefix = b"".join(blk(t_pref, i) for i in range(N))
print(f"[*] prefix blocks = {N}")

# 2. T = |ITEM:P250|TIER:
t_len = (-H_LEN) % 16
T = blk(enc(b"A" * t_len), (H_LEN + t_len) // 16)

# 3. G = GOLD|ITEM:P250|T
G = blk(enc(b"B" * t_len + b"GOLD"), (H_LEN + t_len) // 16)

# 4. H0 = block pertama header
H0 = blk(t_pref, 0)

# 5. X = AAAAAAAAAA|ITEM:
base = (-H_LEN - 6) % 16
x_len = base if base >= 10 else base + 16
X = blk(enc(b"A" * x_len), (H_LEN + x_len - 10) // 16)

# 6. F = KNIFE + \x0b*11  (unpad → "KNIFE")
F = blk(enc(b"C" * t_len + b"KNIFE" + b"\x0b" * 11), (H_LEN + t_len) // 16)

forged = prefix + T + G + H0 + X + F
print(f"[*] forged len = {len(forged)}")
assert len(forged) % 16 == 0
assert len(forged) <= 160

io.sendlineafter(b">> ", b"2")
io.sendlineafter(b"Drop Ticket (hex): ", forged.hex().encode())
print(io.recvall(timeout=3).decode(errors="replace"))