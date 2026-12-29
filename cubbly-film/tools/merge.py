"""merge.py <outdir> : reads pictures from shoot.cjs on stdin and saves one per film frame. Slices of a fast frame are averaged as light, which is what an open shutter does."""
import sys, struct, os, numpy as np, cv2
O = sys.argv[1]; I = sys.stdin.buffer; x = np.arange(256) / 255; LIN = np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4).astype(np.float32); y = np.arange(65536) / 65535; ENC = np.round(255 * np.where(y <= .0031308, y * 12.92, 1.055 * np.maximum(y, 1e-9) ** (1 / 2.4) - .055)).astype(np.uint8); acc = al = None
while (h := I.read(16)) and len(h) == 16:
    f, k, n, L = struct.unpack('<4I', h); b = np.frombuffer(I.read(L), np.uint8)
    if n == 1: open(f'{O}/{f:04d}.{"png" if b[1] == 80 else "jpg"}', 'wb').write(b.tobytes()); continue
    im = cv2.imdecode(b, cv2.IMREAD_UNCHANGED); a = im[..., 3:].astype(np.float32) / 255 if im.shape[2] == 4 else None; c = LIN[im[..., :3]] * (1 if a is None else a)
    if k == 0: acc, al = c, a
    else: acc = acc + c; al = None if a is None else al + a
    if k == n - 1:
        c, a = (acc / n, None) if al is None else (acc / np.maximum(al, 1e-6), al / n); o = ENC[(np.clip(c, 0, 1) * 65535).astype(np.uint16)]
        if a is None: cv2.imwrite(f'{O}/{f:04d}.jpg', o, [cv2.IMWRITE_JPEG_QUALITY, 97])
        else: cv2.imwrite(f'{O}/{f:04d}.png', np.dstack([o, np.round(a * 255).astype(np.uint8)]), [cv2.IMWRITE_PNG_COMPRESSION, 2])
