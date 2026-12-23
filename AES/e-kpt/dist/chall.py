# NCW Final 2026 - E-KPT

import os
import socketserver
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

BLOCK = 16

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
CYAN = "\033[36m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
RED = "\033[31m"
BLUE = "\033[34m"


def box(lines, width=50):
    top = CYAN + "+" + "=" * width + "+" + RESET
    bot = CYAN + "+" + "=" * width + "+" + RESET
    out = [top]
    for ln in lines:
        padn = width - len(ln)
        left = padn // 2
        right = padn - left
        out.append(
            CYAN + "|" + RESET + " " * left + BOLD + ln + RESET
            + " " * right + CYAN + "|" + RESET
        )
    out.append(bot)
    return "\n".join(out)


BANNER = box([
    "E-KPT  -  Kelurahan Konoha",
    "Sistem Verifikasi E-KPT Online",
])

INTRO = (
    DIM
    + "Buat apa digital kalau masih perlu fotocopy.\n"
    + "Semua token kan udah dienkripsi."
    + RESET
)

MENU = (
    "\n"
    + "  " + GREEN + "1" + RESET + ")  Daftar E-KPT baru\n"
    + "  " + GREEN + "2" + RESET + ")  Daftar E-KPT terdaftar hari ini\n"
    + "  " + GREEN + "3" + RESET + ")  Verifikasi E-KPT pakai token\n"
    + "  " + YELLOW + "4" + RESET + ")  Suap Pak Lurah\n"
    + "  " + RED + "5" + RESET + ")  Keluar\n"
    + BOLD + "Pilihan: " + RESET
)


def load_flag():
    f = os.environ.get("FLAG")
    if f:
        return f.strip()
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "flag.txt")) as fh:
            return fh.read().strip()
    except OSError:
        return "NCW26{REDACTED}"


FLAG = load_flag()

KEY = os.urandom(16)

LURAH_PT = (
    "role=lurah;nik=FIKTIF00000000;nama=Naruto;kec=Konoha;rahasia=" + FLAG
).encode()

WARGA = ["Sasuke", "Sakura", "Wowo", "Buna", "Budi"]


def enc(pt: bytes) -> bytes:
    iv = os.urandom(BLOCK)
    c = AES.new(KEY, AES.MODE_CBC, iv)
    return iv + c.encrypt(pad(pt, BLOCK))


def dec_check(blob: bytes):
    if len(blob) < 2 * BLOCK or len(blob) % BLOCK != 0:
        return None
    iv, ct = blob[:BLOCK], blob[BLOCK:]
    try:
        c = AES.new(KEY, AES.MODE_CBC, iv)
        pt = c.decrypt(ct)
        return unpad(pt, BLOCK)
    except Exception:
        return None


LURAH_TOKEN = enc(LURAH_PT)


class Handler(socketserver.StreamRequestHandler):
    timeout = 20
    wbufsize = -1
    disable_nagle_algorithm = True

    def w(self, s: str = ""):
        self.wfile.write((s + "\n").encode())

    def prompt(self, s: str):
        self.wfile.write(s.encode())
        self.wfile.flush()

    def handle(self):
        try:
            self.w("")
            self.w(BANNER)
            self.w(INTRO)

            while True:
                self.prompt(MENU)

                line = self.rfile.readline()
                if not line:
                    return
                ch = line.strip().decode(errors="ignore")

                if ch == "1":
                    tok = enc(b"role=warga;nik=FIKTIF00000001;nama=Tamu")
                    self.w(GREEN + "[+]" + RESET + " Token E-KPT Anda (hex):")
                    self.w("    " + tok.hex())

                elif ch == "2":
                    self.w(BOLD + CYAN
                           + "== E-KPT terdaftar hari ini ==" + RESET
                           + DIM + "  (data fiktif)" + RESET)
                    self.w(DIM + "  " + "-" * 44 + RESET)
                    for nama in WARGA:
                        t = enc(("role=warga;nama=" + nama).encode())
                        self.w("  " + BLUE + "o" + RESET + " " + nama)
                        self.w("    " + t.hex())
                    self.w("")
                    self.w("  " + YELLOW + "* Naruto" + RESET
                           + DIM + "  (pak lurah)" + RESET)
                    self.w("    Token Pak Lurah: " + LURAH_TOKEN.hex())

                elif ch == "3":
                    self.prompt(BOLD + "Token (hex): " + RESET)
                    raw = self.rfile.readline().strip()
                    try:
                        blob = bytes.fromhex(raw.decode(errors="ignore"))
                    except ValueError:
                        self.w(RED + "[!] E-KPT rusak, data tidak terbaca."
                               + RESET)
                        continue

                    pt = dec_check(blob)
                    if pt is None:
                        self.w(RED + "[!] E-KPT rusak, data tidak terbaca."
                               + RESET)
                    elif b"role=lurah" in pt:
                        self.w(YELLOW
                               + "[*] Selamat datang kembali, Pak Lurah."
                               + RESET)
                    else:
                        self.w(GREEN
                               + "[+] E-KPT terverifikasi. Anda warga biasa."
                               + RESET)

                elif ch == "4":
                    self.w(RED + BOLD + "  Hey, say no to korupsi." + RESET)
                    self.w(GREEN
                           + "  Cukup negara ini aja yang hancur, "
                           + "soal ini jangan." + RESET)

                elif ch == "5":
                    self.w(DIM + "Sampai jumpa." + RESET)
                    return

                else:
                    self.w(DIM + "Pilihan tidak dikenal." + RESET)
        except Exception:
            return


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "2026"))
    print("[*] listening on %s:%d" % (host, port))
    Server((host, port), Handler).serve_forever()
