"""Black copy of the Space Invaders projection (projection_2d.pdf, made by
matplotlib): every RGB color of the content stream is set to black, for the
first step of the "Clustering the latent space of a Space Invaders agent"
frame. Usage: python3 scripts/blacken_pdf.py input.pdf output.pdf"""
import re, zlib, sys
src, dst = sys.argv[1], sys.argv[2]
d = open(src, 'rb').read()
m = re.search(rb'1 0 obj(.*?)stream\n', d, re.S)
# locate the first content stream (object with /Filter /FlateDecode and most data)
best = None
for m in re.finditer(rb'(\d+) 0 obj\n<<(.*?)>>\s*stream\n', d, re.S):
    start = m.end(); end = d.index(b'endstream', start)
    if best is None or end - start > best[2] - best[1]:
        best = (m, start, end)
m, start, end = best
raw = d[start:end].rstrip(b'\n')
dec = zlib.decompress(raw)
num = rb'-?[\d.]+'
dec2, n = re.subn(rb'(?<![\w.])' + num + rb'\s+' + num + rb'\s+' + num + rb'\s+(rg|RG)\b', lambda x: b'0 0 0 ' + x.group(1), dec)
print('replaced', n)
comp = zlib.compress(dec2, 9)
hdr = m.group(2)
# /Length may be an indirect reference: find it
lm = re.search(rb'/Length (\d+) 0 R', hdr)
out = d[:start] + comp + b'\n' + d[end:]
if lm:
    out = re.sub(rb'(\n' + lm.group(1) + rb' 0 obj\n)\d+(\nendobj)', lambda x: x.group(1) + str(len(comp)).encode() + x.group(2), out)
else:
    newhdr = re.sub(rb'/Length \d+', b'/Length ' + str(len(comp)).encode(), hdr)
    out = out.replace(b'<<' + hdr + b'>>', b'<<' + newhdr + b'>>', 1)
# rebuild xref
offsets = {int(x.group(1)): x.start(1) for x in re.finditer(rb'(?:^|\n)(\d+) 0 obj', out)}
for k in list(offsets):
    offsets[k] = out.index(str(k).encode() + b' 0 obj', offsets[k])
xs = out.rindex(b'\nxref\n') + 1
size = max(offsets) + 1
table = b'xref\n0 %d\n0000000000 65535 f \n' % size
for i in range(1, size):
    table += (b'%010d 00000 n \n' % offsets[i]) if i in offsets else b'0000000000 65535 f \n'
trailer_start = out.index(b'trailer', xs)
trailer = out[trailer_start:out.index(b'startxref', trailer_start)]
out = out[:xs] + table + trailer + b'startxref\n%d\n%%%%EOF\n' % xs
open(dst, 'wb').write(out)
