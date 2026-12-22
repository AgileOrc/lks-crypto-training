from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
import hashlib

p = 931715437335524654103545879441249953369
E = EllipticCurve(GF(p), [931715437335524654103545879437858858585, 931715437335524654103545801455112840793])
huss = E(1841450180694757096817378865560873368, 120341079176668529793788932300453638850)
me = E(403358164565585672705925581588525970616, 831797626763766386032212906294631833140)
meta_x = GF(p)(807673003990542249701464029069725091233)
iv = bytes.fromhex('f95f23e18e17d7d43a7c49ce24d74686')
ct = bytes.fromhex('723e19cdc81cb0ee43e4918caa8d2590ecb6251051a4fec9d26e9a562993696b72d992b76093837b1e3ed2803dade9c411bdc01ca3366e6d82648a9a502ef647db1cf40ee010bc9ea7c2875bb1875e02c88ba466a1cd750716edc023b80cf24bf216c271542bc526a92b5403e9416029')

assert E.order() == p

def smart(P, Q):
    Eqp = EllipticCurve(Qp(p, 2), [ZZ(t) + randint(0, p) * p for t in E.a_invariants()])
    def phi(R):
        for L in Eqp.lift_x(ZZ(R[0]), all=True):
            if GF(p)(L.xy()[1]) == R[1]:
                x, y = (p * L).xy()
                return -x / y
    return ZZ(phi(Q) / phi(P))

my_secret = smart(huss, me)

meta = E.base_extend(GF(p**2, "u")).lift_x(meta_x)
sixseven = my_secret * meta
key = hashlib.sha256(str(ZZ(sixseven[0].polynomial()[0])).encode()).digest()[:16]
print(unpad(AES.new(key, AES.MODE_CBC, iv).decrypt(ct), 16))
