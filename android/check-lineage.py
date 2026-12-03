#!/usr/bin/env python3
"""Checks the proof-of-rotation inside each APK (no extra tools needed).

usage: check-lineage.py <old cert sha256> <new cert sha256> <apk>...

Android lets an update signed with the NEW key replace an app installed with the OLD key only if the
proof grants the old key the "installed data" capability. "rollback" must stay off, so an APK signed
only with the old key can never replace the app again once a phone has the new one.
"""
import hashlib, struct, sys

INSTALLED_DATA, ROLLBACK = 1, 8

def lp(b, p):
    n = struct.unpack("<I", b[p:p + 4])[0]
    return b[p + 4:p + 4 + n], p + 4 + n

def lineage(path):
    data = open(path, "rb").read()
    eocd = data.rfind(b"PK\x05\x06")
    cd = struct.unpack("<I", data[eocd + 16:eocd + 20])[0]
    if data[cd - 16:cd] != b"APK Sig Block 42":
        sys.exit(f"{path}: no APK signing block")
    size = struct.unpack("<Q", data[cd - 24:cd - 16])[0]
    blk, pos = data[cd - size - 8:cd - 24], 8
    while pos < len(blk):
        ln = struct.unpack("<Q", blk[pos:pos + 8])[0]
        bid = struct.unpack("<I", blk[pos + 8:pos + 12])[0]
        val, pos = blk[pos + 12:pos + 8 + ln], pos + 8 + ln
        if bid != 0xF05368C0:                         # APK Signature Scheme v3
            continue
        seq, _ = lp(val, 0)
        signer, _ = lp(seq, 0)
        sd, _ = lp(signer, 0)
        _, r = lp(sd, 0); _, r = lp(sd, r); r += 8    # digests, certificates, min/max SDK
        attrs, _ = lp(sd, r)
        a = 0
        while a < len(attrs):
            at, a = lp(attrs, a)
            if struct.unpack("<I", at[:4])[0] == 0x3BA06F8C:   # proof-of-rotation
                pr, x, nodes = at[8:], 0, []
                while x < len(pr):
                    node, x = lp(pr, x)
                    sdat, q = lp(node, 0)
                    cert, _ = lp(sdat, 0)
                    nodes.append((hashlib.sha256(cert).hexdigest(), struct.unpack("<I", node[q:q + 4])[0]))
                return nodes
    return []

old, new = sys.argv[1].lower(), sys.argv[2].lower()
for apk in sys.argv[3:]:
    nodes = lineage(apk)
    certs = [c for c, _ in nodes]
    if certs != [old, new]:
        sys.exit(f"::error::{apk}: proof of rotation should be old -> new key, found {certs}")
    flags = nodes[0][1]
    if not flags & INSTALLED_DATA:
        sys.exit(f"::error::{apk}: old key lacks 'installed data' - phones on the old key would refuse this update")
    if flags & ROLLBACK:
        sys.exit(f"::error::{apk}: old key has 'rollback' - an old-key APK could replace the app again")
    print(f"{apk}: proof of rotation OK (old key may hand over to the new one, never roll back)")
