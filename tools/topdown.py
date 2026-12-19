"""Top-down PNG map of object positions in the port's space.bin.
Usage: python -I topdown.py X0 X1 Z0 Z1 SCALE out.png   (e.g. -125 -55 -25 45 11 map.png)
Run tune.py install (or diff) first so the port files are extracted."""
import struct, zlib, math, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d=open(os.path.join(ROOT,'extracted','ny2027','spaces','Dock_NewYear2027','space.bin'),'rb').read()
pts=[]
for o in range(0,len(d)-64,4):
    m=struct.unpack_from('<16f',d,o)
    if all(math.isfinite(v) for v in m) and abs(m[3])<1e-4 and abs(m[7])<1e-4 and abs(m[11])<1e-4 and abs(m[15]-1)<1e-4:
        pts.append((m[12],m[13],m[14]))
X0,X1,Z0,Z1=[int(v) for v in sys.argv[1:5]]; S=int(sys.argv[5])
W=(X1-X0)*S; H=(Z1-Z0)*S
img=[[ (20,20,30) for _ in range(W)] for _ in range(H)]
def put(x,z,c,r=1):
    px=int((x-X0)*S); pz=int((Z1-z)*S)
    for dx in range(-r,r+1):
        for dz in range(-r,r+1):
            if 0<=px+dx<W and 0<=pz+dz<H: img[pz+dz][px+dx]=c
for gx in range(X0+10-X0%10,X1,10):
    for z in range(H): img[z][(gx-X0)*S]=(70,70,80) if gx%50 else (120,120,140)
for gz in range(Z0+10-Z0%10,Z1,10):
    for x in range(W): img[(Z1-gz)*S][x]=(70,70,80) if gz%50 else (120,120,140)
for x,y,z in pts:
    t=max(0,min(1,(y+1)/8)); put(x,z,(int(80+175*t),int(200-120*t),int(255-200*t)),1)
put(-99.5,11.5,(255,0,255),3); put(-97.85,11.3,(0,255,0),3); put(-106.2,18.0,(255,255,255),4)
rows=b''.join(b'\0'+bytes(sum(r,())) for r in img)
def chunk(t,b): return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff)
open(sys.argv[6],'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',W,H,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(rows,9))+chunk(b'IEND',b''))
print(W,H,len(pts))
