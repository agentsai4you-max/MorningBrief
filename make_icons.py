#!/usr/bin/env python3
import struct, zlib, base64

def make_png(size, bg=(14,14,15), fg=(200,184,154)):
    """Create minimal PNG icon"""
    w = h = size
    # Create pixel data - simple sun/circle icon
    pixels = []
    cx, cy = w//2, h//2
    r_outer = w * 0.35
    r_inner = w * 0.22
    
    for y in range(h):
        row = []
        for x in range(w):
            dx, dy = x - cx, y - cy
            dist = (dx*dx + dy*dy) ** 0.5
            
            # Background
            r, g, b = bg
            
            # Outer glow ring
            if r_inner < dist < r_outer:
                t = 1 - abs(dist - (r_inner + r_outer)/2) / ((r_outer - r_inner)/2)
                t = max(0, min(1, t))
                r = int(bg[0] + (fg[0]-bg[0]) * t)
                g = int(bg[1] + (fg[1]-bg[1]) * t)
                b = int(bg[2] + (fg[2]-bg[2]) * t)
            
            row.extend([r, g, b, 255])
        pixels.append(bytes(row))
    
    def chunk(name, data):
        c = name + data
        return struct.pack('>I', len(data)) + c + struct.pack('>I', zlib.crc32(c) & 0xffffffff)
    
    ihdr = struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)
    raw = b''.join(b'\x00' + row for row in pixels)
    idat = zlib.compress(raw)
    
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', ihdr)
    png += chunk(b'IDAT', idat)
    png += chunk(b'IEND', b'')
    return png

with open('icon-192.png', 'wb') as f:
    f.write(make_png(192))
print("icon-192.png created")

with open('icon-512.png', 'wb') as f:
    f.write(make_png(512))
print("icon-512.png created")
