# NCW Final 2026 - The New Intern
from sage.all import *
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
import hashlib
import os
from secret import FLAG

def encrypt_flag(shared_x):
    key = hashlib.sha256(str(shared_x).encode()).digest()[:16]
    iv = os.urandom(16)
    ct = AES.new(key, AES.MODE_CBC, iv).encrypt(pad(FLAG, 16))
    return {"iv": iv.hex(), "encrypted_flag": ct.hex()}

p = 931715437335524654103545879441249953369
a = 931715437335524654103545879437858858585
b = 931715437335524654103545801455112840793
E = EllipticCurve(GF(p), [a, b])

huss = E(1841450180694757096817378865560873368, 120341079176668529793788932300453638850)

meta_x = GF(p)(807673003990542249701464029069725091233)
another_E = E.base_extend(GF(p**2, "u"))
meta = another_E.lift_x(meta_x)

my_secret = randint(1, p)
me = my_secret * huss

sixseven = my_secret * meta

print(f"me = {me.xy()}")
print(f"ciphertext = {encrypt_flag(ZZ(sixseven[0].polynomial()[0]))}")
