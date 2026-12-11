#!/usr/bin/env python3
"""
CyberBee - P3 : test du honeypot Cowrie depuis une AUTRE machine.

    pip install paramiko
    python3 test_cowrie.py <IP_de_la_VM_hote> [--ssh-port 2222] [--telnet-port 2223]

Scenarios joues :
  SSH    1) connexion refusee (root / root)
         2) connexion acceptee (root / mot de passe quelconque) + commandes
  Telnet 3) connexion acceptee (root / mot de passe quelconque) + commandes

Chaque execution envoie un marqueur unique (echo CYBERBEE_TEST_xxxx) pour
retrouver les evenements dans ./logs/cowrie/cowrie.json sur l'hote.
Code de sortie : 0 si tout est OK, 1 sinon.
"""

import argparse
import re
import secrets
import socket
import sys
import time

try:
    import paramiko
except ImportError:
    sys.exit("paramiko manquant : pip install paramiko")

IAC, DONT, DO, WONT, WILL, SB, SE = 255, 254, 253, 252, 251, 250, 240
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")


def clean(text):
    """Retire les sequences ANSI et les \\r pour un affichage lisible."""
    return ANSI.sub("", text).replace("\r", "").strip()


def ssh_refused(host, port):
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(host, port=port, username="root", password="root",
                       timeout=10, allow_agent=False, look_for_keys=False)
    except paramiko.AuthenticationException:
        return True, "authentification refusee (attendu)"
    finally:
        client.close()
    return False, "connexion ACCEPTEE alors qu'elle devait etre refusee"


def ssh_accepted(host, port, marker):
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    password = "Test-" + secrets.token_hex(4)
    client.connect(host, port=port, username="root", password=password,
                   timeout=10, allow_agent=False, look_for_keys=False)
    banner = client.get_transport().remote_version
    # Shell interactif (comme un attaquant humain). On evite exec_command :
    # Cowrie ferme le canal exec avant que paramiko ait lu la reponse.
    chan = client.invoke_shell(width=120, height=40)
    chan.settimeout(10)
    chan.send(f"whoami; uname -a; echo {marker}_SSH\n")
    output, deadline = "", time.time() + 10
    while time.time() < deadline and output.count(f"{marker}_SSH") < 2:
        if chan.recv_ready():
            output += chan.recv(4096).decode(errors="replace")
        else:
            time.sleep(0.1)
    chan.send("exit\n")
    client.close()
    # 2 occurrences : la commande renvoyee en echo + sa sortie
    ok = output.count(f"{marker}_SSH") >= 2
    return ok, f"banniere {banner}\n{clean(output)}"


class RawTelnet:
    """Client telnet minimal (telnetlib n'existe plus depuis Python 3.13)."""

    def __init__(self, host, port):
        self.sock = socket.create_connection((host, port), timeout=10)
        self.buf = b""
        self.remote_on = set()  # options que le serveur a activees (WILL)

    def _negotiate(self, cmd, opt):
        # On n'active rien de notre cote (WONT) ; on accepte ce que le serveur
        # active (DO) et on acquitte ce qu'il desactive (DONT). Cowrie attend
        # cet acquittement du WONT ECHO apres le mot de passe.
        if cmd == DO:
            self.sock.sendall(bytes([IAC, WONT, opt]))
        elif cmd == WILL and opt not in self.remote_on:
            self.remote_on.add(opt)
            self.sock.sendall(bytes([IAC, DO, opt]))
        elif cmd == WONT and opt in self.remote_on:
            self.remote_on.discard(opt)
            self.sock.sendall(bytes([IAC, DONT, opt]))

    def _recv(self):
        data = self.sock.recv(4096)
        if not data:
            raise ConnectionError("connexion fermee par le serveur")
        out, i = bytearray(), 0
        while i < len(data):
            b = data[i]
            if b == IAC and i + 1 < len(data):
                cmd = data[i + 1]
                if cmd in (DO, DONT, WILL, WONT) and i + 2 < len(data):
                    self._negotiate(cmd, data[i + 2])
                    i += 3
                    continue
                if cmd == SB:
                    end = data.find(bytes([IAC, SE]), i)
                    i = len(data) if end == -1 else end + 2
                    continue
                i += 2
                continue
            out.append(b)
            i += 1
        self.buf += bytes(out)

    def read_until(self, *tokens, timeout=10):
        deadline = time.time() + timeout
        while time.time() < deadline:
            for t in tokens:
                if t in self.buf:
                    idx = self.buf.index(t) + len(t)
                    chunk, self.buf = self.buf[:idx], self.buf[idx:]
                    return chunk.decode(errors="replace")
            self.sock.settimeout(max(0.1, deadline - time.time()))
            try:
                self._recv()
            except socket.timeout:
                break
        raise TimeoutError(f"attendu {tokens!r}, recu {self.buf[-200:]!r}")

    def send_line(self, text):
        self.sock.sendall(text.encode() + b"\r\n")

    def close(self):
        self.sock.close()


def telnet_accepted(host, port, marker):
    t = RawTelnet(host, port)
    try:
        t.read_until(b"login: ")
        t.send_line("root")
        t.read_until(b"assword: ")
        t.send_line("Test-" + secrets.token_hex(4))
        t.read_until(b"# ", b"$ ")
        t.send_line("whoami")
        who = t.read_until(b"# ", b"$ ")
        t.send_line(f"echo {marker}_TELNET")
        echo = t.read_until(b"# ", b"$ ")
        t.send_line("exit")
    finally:
        t.close()
    ok = f"{marker}_TELNET" in echo
    return ok, clean(who + echo)


def main():
    p = argparse.ArgumentParser(description="Test du honeypot Cowrie CyberBee")
    p.add_argument("host", help="IP de la VM hote (ex. 192.168.95.129)")
    p.add_argument("--ssh-port", type=int, default=2222)
    p.add_argument("--telnet-port", type=int, default=2223)
    a = p.parse_args()

    marker = "CYBERBEE_TEST_" + secrets.token_hex(3).upper()
    tests = [
        ("SSH    refus root/root", lambda: ssh_refused(a.host, a.ssh_port)),
        ("SSH    connexion + commandes", lambda: ssh_accepted(a.host, a.ssh_port, marker)),
        ("Telnet connexion + commandes", lambda: telnet_accepted(a.host, a.telnet_port, marker)),
    ]

    failures = 0
    for name, fn in tests:
        try:
            ok, detail = fn()
        except Exception as e:  # noqa: BLE001 - on veut tout afficher
            ok, detail = False, f"{type(e).__name__}: {e}"
        failures += not ok
        print(f"[{'OK' if ok else 'ECHEC'}] {name}")
        for line in detail.splitlines():
            print(f"        {line}")

    print()
    print(f"Marqueur de cette execution : {marker}")
    print("Sur la VM hote, verifier les logs avec :")
    print(f"  grep {marker} logs/cowrie/cowrie.json")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
