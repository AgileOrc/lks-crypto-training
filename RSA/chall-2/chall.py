from Crypto.Util.number import getPrime, bytes_to_long, inverse
from math import gcd
import random

m = bytes_to_long(b'flag{REDACTED}')

p = getPrime(512)
q = getPrime(512)
n = p * q
phi = (p - 1) * (q - 1)

while True:
    d = (1 << 251) | random.getrandbits(251)
    if gcd(d, phi) == 1:
        break
e = inverse(d, phi)

c = pow(m, e, n)

s = (1 << 1023) | random.getrandbits(1023)
S = e + s
P = e * s

print(f"n = {n}")
print(f"S = {S}")
print(f"P = {P}")
print(f"c = {c}")



# P + S + 1 = (e + 1) (s + 1)
"""
(e+s)^2 = e^2 + 2es + s^2
S^2 - 4P = (e-s)^2
sqrt(S^2 - 4P) = e-s

(e-s + S)/2 = e

e = d^-1 (mod phi)
ed = 1 (mod phi)
d = e^-1 (mod phi)
d = inverse(e, phi)
"""