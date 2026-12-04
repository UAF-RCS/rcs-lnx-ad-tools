#!/usr/bin/python3
"""A tiny in-memory LDAP v3 server for testing lat with the real OpenLDAP clients.

Speaks just enough BER for ldapsearch and ldapmodify over plain ldap://127.0.0.1: simple bind,
search (base/one/sub; and, or, not, equality, presence filters; attribute selection; "1.1"),
modify (add/delete/replace) and unbind. Controls such as paged results are accepted and ignored.

Usage: mock_ldap.py --data DIRECTORY.json --password PW --port-file FILE [--log FILE]
The directory file is {dn: {attribute: [values]}}; a value "base64:..." is sent as raw bytes.
Each bind is appended to --log as a JSON line {"dn": ..., "password": ..., "ok": ...}.
"""

import argparse
import base64
import json
import socketserver
import sys
import threading

# ---- BER ------------------------------------------------------------------------------------


def read_tlv(buf, i):
    tag = buf[i]
    length = buf[i + 1]
    i += 2
    if length & 0x80:
        n = length & 0x7F
        length = int.from_bytes(buf[i:i + n], "big")
        i += n
    return tag, buf[i:i + length], i + length


def children(content):
    i, out = 0, []
    while i < len(content):
        tag, value, i = read_tlv(content, i)
        out.append((tag, value))
    return out


def enc(tag, content):
    n = len(content)
    if n < 0x80:
        head = bytes([n])
    else:
        b = n.to_bytes((n.bit_length() + 7) // 8, "big")
        head = bytes([0x80 | len(b)]) + b
    return bytes([tag]) + head + content


def enc_int(value, tag=0x02):
    return enc(tag, value.to_bytes(max(1, (value.bit_length() + 8) // 8), "big", signed=True))


def octets(value):
    return enc(0x04, value if isinstance(value, bytes) else value.encode("utf-8"))


def seq(*parts, tag=0x30):
    return enc(tag, b"".join(parts))


def result(msgid, op_tag, code, message=""):
    return seq(enc_int(msgid), seq(enc_int(code, 0x0A), octets(""), octets(message), tag=op_tag))


# ---- directory --------------------------------------------------------------------------------


class Directory:
    def __init__(self, data, password):
        self.lock = threading.Lock()
        self.password = password
        self.entries = {}
        for dn, attrs in data.items():
            self.entries[dn] = {a: [self._raw(v) for v in vals] for a, vals in attrs.items()}

    @staticmethod
    def _raw(value):
        if isinstance(value, str) and value.startswith("base64:"):
            return base64.b64decode(value[7:])
        return value.encode("utf-8")

    def find(self, dn):
        for key in self.entries:
            if key.lower() == dn.lower():
                return key
        return None

    def values(self, attrs, name):
        for key, vals in attrs.items():
            if key.lower() == name.lower():
                return vals
        return []

    def in_scope(self, dn, base, scope):
        d, b = dn.lower(), base.lower()
        if scope == 0:
            return d == b
        if not d.endswith("," + b):
            return scope == 2 and d == b
        if scope == 2:
            return True
        return "," not in d[: -len(b) - 1].replace("\\,", "")  # one level

    def match(self, attrs, tag, content):
        if tag == 0xA0:
            return all(self.match(attrs, t, c) for t, c in children(content))
        if tag == 0xA1:
            return any(self.match(attrs, t, c) for t, c in children(content))
        if tag == 0xA2:
            (t, c), = children(content)
            return not self.match(attrs, t, c)
        if tag == 0xA3:
            (_, name), (_, value) = children(content)
            want = value.lower()
            return any(v.lower() == want for v in self.values(attrs, name.decode()))
        if tag == 0x87:
            return bool(self.values(attrs, content.decode()))
        return False


# ---- protocol ---------------------------------------------------------------------------------


class Handler(socketserver.BaseRequestHandler):
    def handle(self):
        buf = b""
        self.bound = False
        while True:
            data = self.request.recv(65536)
            if not data:
                return
            buf += data
            while len(buf) >= 2:
                try:
                    tag, content, end = read_tlv(buf, 0)
                except IndexError:
                    break
                if end > len(buf):
                    break
                buf = buf[end:]
                if not self.message(content):
                    return

    def message(self, content):
        parts = children(content)
        msgid = int.from_bytes(parts[0][1], "big", signed=True)
        op_tag, op = parts[1]
        server = self.server
        if op_tag == 0x60:  # bind
            items = children(op)
            dn = items[1][1].decode()
            password = items[2][1].decode("utf-8", errors="replace")
            ok = password == server.directory.password
            with server.directory.lock:
                if server.log:
                    with open(server.log, "a", encoding="utf-8") as f:
                        f.write(json.dumps({"dn": dn, "password": password, "ok": ok}) + "\n")
            self.bound = ok
            self.send(result(msgid, 0x61, 0 if ok else 49, "" if ok else "invalid credentials"))
        elif op_tag == 0x42:  # unbind
            return False
        elif op_tag == 0x63:  # search
            self.search(msgid, op)
        elif op_tag == 0x66:  # modify
            self.modify(msgid, op)
        elif op_tag == 0x50:  # abandon
            pass
        else:
            self.send(result(msgid, op_tag + 1, 53, "unsupported"))
        return True

    def send(self, data):
        self.request.sendall(data)

    def search(self, msgid, op):
        directory = self.server.directory
        if not self.bound:
            self.send(result(msgid, 0x65, 1, "bind first"))
            return
        items = children(op)
        base = items[0][1].decode()
        scope = int.from_bytes(items[1][1], "big")
        ftag, fcontent = items[6]
        wanted = [v.decode() for _, v in children(items[7][1])]
        with directory.lock:
            if directory.find(base) is None:
                self.send(result(msgid, 0x65, 32, "no such object"))
                return
            for dn, attrs in sorted(directory.entries.items()):
                if not directory.in_scope(dn, base, scope) or not directory.match(attrs, ftag, fcontent):
                    continue
                if "1.1" in wanted:
                    selected = {}
                elif not wanted or "*" in wanted:
                    selected = attrs
                else:
                    lower = {w.lower() for w in wanted}
                    selected = {a: v for a, v in attrs.items() if a.lower() in lower}
                body = b"".join(
                    seq(octets(a), seq(*(octets(v) for v in vals), tag=0x31))
                    for a, vals in selected.items())
                self.send(seq(enc_int(msgid), seq(octets(dn), seq(body), tag=0x64)))
        self.send(result(msgid, 0x65, 0))

    def modify(self, msgid, op):
        directory = self.server.directory
        if not self.bound:
            self.send(result(msgid, 0x67, 50, "bind first"))
            return
        items = children(op)
        with directory.lock:
            dn = directory.find(items[0][1].decode())
            if dn is None:
                self.send(result(msgid, 0x67, 32, "no such object"))
                return
            attrs = directory.entries[dn]
            staged = {a: list(v) for a, v in attrs.items()}
            for _, change in children(items[1][1]):
                (_, opcode), (_, mod) = children(change)
                operation = int.from_bytes(opcode, "big")
                (_, name), (_, vals) = children(mod)
                name = name.decode()
                values = [v for _, v in children(vals)]
                key = next((a for a in staged if a.lower() == name.lower()), name)
                current = staged.setdefault(key, [])
                lower = [c.lower() for c in current]
                if operation == 0:
                    for v in values:
                        if v.lower() in lower:
                            self.send(result(msgid, 0x67, 68, "value already exists"))
                            return
                        current.append(v)
                elif operation == 1:
                    for v in values:
                        if v.lower() not in [c.lower() for c in current]:
                            self.send(result(msgid, 0x67, 16, "no such attribute value"))
                            return
                        current[:] = [c for c in current if c.lower() != v.lower()]
                elif operation == 2:
                    staged[key] = values
            directory.entries[dn] = {a: v for a, v in staged.items() if v}
        self.send(result(msgid, 0x67, 0))


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--password", required=True)
    ap.add_argument("--port-file", required=True)
    ap.add_argument("--log")
    args = ap.parse_args()
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)
    server = Server(("127.0.0.1", 0), Handler)
    server.directory = Directory(data, args.password)
    server.log = args.log
    with open(args.port_file + ".tmp", "w", encoding="utf-8") as f:
        f.write(str(server.server_address[1]))
    import os
    os.replace(args.port_file + ".tmp", args.port_file)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
