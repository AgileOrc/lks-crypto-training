from Crypto.Util.number import getPrime, bytes_to_long

FLAG = b"flag{REDACTED}"

p = getPrime(1024)
q = getPrime(1024)
N = p * q
e = 65537

m = bytes_to_long(FLAG)
c = pow(m, e, N)

print(f"N = {N}")
print(f"e = {e}")
print(f"c = {c}")
print(f"leak = {p >> 200}")
