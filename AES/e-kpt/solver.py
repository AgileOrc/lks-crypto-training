from pwn import *

conn = remote('127.0.0.1', 2026)

conn.recvuntil(b'Pilihan: ')
conn.sendline(b'2')

data = conn.recvuntil(b'Pilihan: ').decode()
LURAH_TOKEN = data.split('Token Pak Lurah: ')[1].split('\n')[0].strip()
print(f'LURAH_TOKEN = {LURAH_TOKEN}')
LURAH_TOKEN = bytes.fromhex(LURAH_TOKEN)

blocks = []
for i in range(0, len(LURAH_TOKEN), 16):
    blocks.append(LURAH_TOKEN[i:i+16])
print(f'blocks len = {len(blocks)}')

def oracle(ct: bytes) -> bool:
    conn.sendline(b'3')
    conn.recvuntil(b'Token (hex): ')
    conn.sendline(ct.hex().encode())
    response = conn.recvuntil(b'Pilihan: ')

    if b'rusak' in response:
        return False
    else :
        return True

def decode_block(block: bytes) -> bytes:
    temp = bytearray(16)
    for pad in range(1, 17):
        i = 16 - pad
        for guess in range(256):
            tries = bytearray(16)
            for j in range(i + 1, 16):
                tries[j] = temp[j] ^ pad
            tries[i] = guess

            if oracle(bytes(tries) + block):
                if pad == 1:
                    tries[i - 1] ^= 0xFF
                    if not oracle(bytes(tries) + block):
                        continue
                temp[i] = guess ^ pad
                break
    return bytes(temp)

pt = b''
for i in range(1, len(blocks)):
    pt += bytes(a ^ b for a, b in zip(decode_block(blocks[i]), blocks[i-1]))

print(pt)