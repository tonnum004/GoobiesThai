# Build the Goobies Thai mod: CSV translations + original Game.locres -> Game.locres -> zzz_GoobiesThai_P.pak
# usage: python make_mod.py [csv] [original.locres] [out.pak]
import sys, struct, io, csv, re, hashlib, os

MAGIC = bytes.fromhex('0E147475674A03FC4A15909DC3377F1B')
LOCRES_PATH = 'Shooter/Content/Localization/Game/en/Game.locres'  # replaces English, so no culture switch needed

def rstr(b):
    n = struct.unpack('<i', b.read(4))[0]
    if n == 0: return ''
    if n < 0: return b.read(-n * 2)[:-2].decode('utf-16le')
    return b.read(n)[:-1].decode('utf-8')

def wstr(s):
    if s.isascii(): return struct.pack('<i', len(s) + 1) + s.encode() + b'\0'
    u = s.encode('utf-16le') + b'\0\0'
    return struct.pack('<i', -(len(u) // 2)) + u

def read_locres(data):
    """-> list of (ns_hash, ns, [(key_hash, key, src_hash, text)]) for locres v3."""
    b = io.BytesIO(data)
    assert b.read(16) == MAGIC and b.read(1)[0] == 3, 'expected locres v3'
    soff = struct.unpack('<q', b.read(8))[0]; here = b.tell(); b.seek(soff)
    strings = []
    for _ in range(struct.unpack('<i', b.read(4))[0]):
        strings.append(rstr(b)); b.read(4)
    b.seek(here); b.read(4)
    out = []
    for _ in range(struct.unpack('<I', b.read(4))[0]):
        nh = struct.unpack('<I', b.read(4))[0]; ns = rstr(b); keys = []
        for _ in range(struct.unpack('<I', b.read(4))[0]):
            kh = struct.unpack('<I', b.read(4))[0]; k = rstr(b)
            sh, idx = struct.unpack('<Ii', b.read(8))
            keys.append((kh, k, sh, strings[idx]))
        out.append((nh, ns, keys))
    return out

def write_locres(nss):
    strings, index, refs = [], {}, []
    body = struct.pack('<I', len(nss))
    for nh, ns, keys in nss:
        body += struct.pack('<I', nh) + wstr(ns) + struct.pack('<I', len(keys))
        for kh, k, sh, text in keys:
            if text not in index: index[text] = len(strings); strings.append(text); refs.append(0)
            refs[index[text]] += 1
            body += struct.pack('<I', kh) + wstr(k) + struct.pack('<Ii', sh, index[text])
    total = sum(len(k) for _, _, k in nss)
    head_len = 16 + 1 + 8 + 4
    tail = struct.pack('<i', len(strings)) + b''.join(wstr(s) + struct.pack('<i', r) for s, r in zip(strings, refs))
    return MAGIC + b'\x03' + struct.pack('<qI', head_len + len(body), total) + body + tail

TOKENS = re.compile(r'<[^>]*>|\{[^}]*\}|\|[^|]*\|')

def apply_csv(nss, csv_path):
    tr = {}
    with open(csv_path, encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            if row.get('Translation', '').strip(): tr[row['key']] = row['Translation']
    used, out = 0, []
    for nh, ns, keys in nss:
        nk = []
        for kh, k, sh, text in keys:
            t = tr.get(f'{ns}/{k}' if ns else k)
            if t is not None:
                if sorted(TOKENS.findall(t)) != sorted(TOKENS.findall(text)):
                    print(f'WARNING {k}: tags/variables differ\n  en: {text!r}\n  th: {t!r}')
                text, used = t, used + 1
            nk.append((kh, k, sh, text))
        out.append((nh, ns, nk))
    print(f'{used} translated / {sum(len(k) for _, _, k in nss)} strings')
    return out

def fnv64_path(path, seed):
    h = (0xcbf29ce484222325 + seed) & 0xFFFFFFFFFFFFFFFF
    for c in path.lower().encode('utf-16le'):
        h = ((h ^ c) * 0x100000001b3) & 0xFFFFFFFFFFFFFFFF
    return h

def write_pak(files):
    """files: {path relative to ../../../: bytes}. Uncompressed, unencrypted pak v11."""
    data, enc, loc = b'', b'', {}
    for path, blob in files.items():
        off = len(data)
        data += struct.pack('<QQQI', 0, len(blob), len(blob), 0) + hashlib.sha1(blob).digest() + b'\0' + struct.pack('<I', 0) + blob
        loc[path] = len(enc)
        # encoded entry: offset & size fit in 32 bits, no compression, no blocks
        enc += struct.pack('<III', (1 << 31) | (1 << 30), off, len(blob))
    seed = 0
    dirs = {'/': {}}
    for path in files:
        parts = path.split('/')
        for i in range(1, len(parts)): dirs.setdefault('/'.join(parts[:i]) + '/', {})
        dirs['/'.join(parts[:-1]) + '/'][parts[-1]] = loc[path]
    fdi = struct.pack('<i', len(dirs)) + b''.join(
        wstr(d) + struct.pack('<i', len(fl)) + b''.join(wstr(n) + struct.pack('<i', o) for n, o in fl.items())
        for d, fl in dirs.items())
    phi = struct.pack('<i', len(files)) + b''.join(struct.pack('<Qi', fnv64_path(p, seed), loc[p]) for p in files) + fdi  # + pruned dir index
    index_off = len(data)
    index_len = len(wstr('../../../')) + 4 + 8 + (4 + 16 + 20) * 2 + 4 + len(enc) + 4
    phi_off = index_off + index_len; fdi_off = phi_off + len(phi)
    index = (wstr('../../../') + struct.pack('<iQ', len(files), seed)
             + struct.pack('<Iqq', 1, phi_off, len(phi)) + hashlib.sha1(phi).digest()
             + struct.pack('<Iqq', 1, fdi_off, len(fdi)) + hashlib.sha1(fdi).digest()
             + struct.pack('<i', len(enc)) + enc + struct.pack('<i', 0))
    assert len(index) == index_len
    footer = (b'\0' * 16 + b'\0' + struct.pack('<IIqq', 0x5A6F12E1, 11, index_off, len(index))
              + hashlib.sha1(index).digest() + b'\0' * 160)
    return data + index + phi + fdi + footer

if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    csv_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, 'thai.csv')
    orig = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, 'Game_en_original.locres')
    out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(here, 'mod', 'zzz_GoobiesThai_P.pak')
    original = open(orig, 'rb').read()
    nss = read_locres(original)
    assert write_locres(nss) == original, 'locres round-trip mismatch'  # self-check of the writer
    loc = write_locres(apply_csv(nss, csv_path))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    files = {LOCRES_PATH: loc}
    font = os.path.join(here, 'fonts', 'ARCO_for_OSX_Thai.ttf')  # built by make_thai_font.py
    if os.path.exists(font):
        files['Shooter/Content/UI/Fonts/ARCO_for_OSX.ufont'] = open(font, 'rb').read()
        print('including Thai font')
    open(out, 'wb').write(write_pak(files))
    print('wrote', out, len(loc), 'byte locres')
