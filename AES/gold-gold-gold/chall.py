# Schematics NPC CTF Qual 2026 - Gold gold gold
import os
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

KEY = os.urandom(16)
FLAG = os.environ.get("FLAG", "FLAG{REDACTED}")

# random 4-hex-char case seed per connection
CASE_ID = os.urandom(2).hex()

# header: 14 bytes ("BOX:3a9f|OPEN:")
HEADER = f"BOX:{CASE_ID}|OPEN:".encode()
# suffix: 20 bytes ("|ITEM:P250|TIER:BLUE")
SUFFIX = b"|ITEM:P250|TIER:BLUE"

def main():
    print("==================================================")
    print("Skin Roller")
    print(f"Active Case Seed: {CASE_ID}")
    print("==================================================")
    while True:
        print("\n1. Unbox Case (Get Drop Ticket)")
        print("2. Redeem Drop Ticket")
        print("3. Cash Out & Exit")
        try:
            choice = input(">> ").strip()
            if choice == "1":
                try:
                    tag = bytes.fromhex(input("Player Tag (hex): ").strip())
                    if len(tag) > 64 or b"|" in tag or b":" in tag:
                        print("[-] Invalid player tag format: '|' and ':' are forbidden")
                        continue
                except ValueError:
                    print("[-] Hex decoding error")
                    continue
                raw = pad(HEADER + tag + SUFFIX, 16)
                ticket = AES.new(KEY, AES.MODE_ECB).encrypt(raw)
                print(f"Drop Ticket: {ticket.hex()}")

            elif choice == "2":
                try:
                    ticket_bytes = bytes.fromhex(input("Drop Ticket (hex): ").strip())
                    if not ticket_bytes or len(ticket_bytes) % 16 != 0 or len(ticket_bytes) > 160:
                        print("[-] Invalid ticket length")
                        continue
                    pt = unpad(AES.new(KEY, AES.MODE_ECB).decrypt(ticket_bytes), 16)
                except Exception:
                    print("[-] Forgery detected: bad padding or corrupted block")
                    continue
                
                try:
                    params = dict(part.split(b":", 1) for part in pt.split(b"|"))
                except ValueError:
                    print("[-] Malformed ticket metadata")
                    continue

                if params.get(b"BOX") != CASE_ID.encode():
                    print("[-] Expired or mismatched case seed!")
                    continue

                if params.get(b"ITEM") == b"KNIFE" and params.get(b"TIER") == b"GOLD":
                    print("\n[+] GOLD GOLD GOLD")
                    print(f"[+] Flag: {FLAG}")
                else:
                    item = params.get(b'ITEM', b'Trash').decode(errors='replace')
                    tier = params.get(b'TIER', b'Blue').decode(errors='replace')
                    print(f"[-] Unboxed: {item} ({tier})")

            elif choice == "3":
                break
        except (EOFError, KeyboardInterrupt):
            break

if __name__ == "__main__":
    main()