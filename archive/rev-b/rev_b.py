"""Rev B • dimensions in mm, +Y front, deck top at Z=0.

Requires numpy, manifold3d 4 and Three.js r160 unpacked under .cadlib/package.
"""
from pathlib import Path
from math import sqrt
import json
import sys
import numpy as np

root = Path(__file__).resolve().parent  # archive/rev-b: outputs land next to this script
lib = root.parents[1] / '.cadlib'
sys.path.insert(0, str(lib))
from manifold3d import CrossSection as C, Manifold as M, Mesh

out = root
signs = (-1, 1)
centers = [(i*112.5/sqrt(2), j*112.5/sqrt(2)) for i in signs for j in signs]

def circle(x, y, r):
    return C.circle(r, 48).translate((x, y))

def rect(x, y, w, h, r=1):
    return C.square((w-2*r, h-2*r), center=True).offset(r, quality=32).translate((x,y))

def slab(profile, z, h):
    solid = profile.extrude(h).translate((0,0,z))
    assert solid.volume() > 0
    return solid

def pin(x,y,z,r,h):
    return slab(circle(x,y,r),z,h)

deck = rect(0,0,118,124,18)
for x,y in centers:
    pod = circle(x,y,17)
    deck += (pod + circle(x*.52,y*.52,11)).hull()
deck = deck.offset(6,quality=48).offset(-6,quality=48)
for x,y in centers:
    deck -= circle(x,y,4.25)
    for i in signs:
        for j in signs:
            deck -= circle(x+i*8,y+j*8,1.75)

stack = [(i*15.25,j*15.25) for i in signs for j in signs]
for x,y in stack:
    deck -= circle(x,y,1.75)
for i in signs:
    deck -= circle(i*9,-54,1.75)
    for j in signs:
        deck -= rect(i*25,j*31,4,22,1.8)
        for a in (25,55):
            deck -= rect(i*a,j*11,3.4,5)
        deck -= rect(i*37,j*34,8,8,3)
    deck -= rect(i*12,49,13,12,4)
    deck -= rect(i*11,-32,9,15,3)
deck -= C([np.array([[-5,47],[5,47],[0,56]])])
frame = slab(deck,-6,6)
for i in signs:
    for j in signs:
        x,y = i*47,j*47
        tube = slab(circle(x,y,8)-circle(x,y,5.3),-58,52)
        frame = M((frame + tube).to_mesh())

tray = rect(0,0,46,36,5)
for i in signs:
    tray -= circle(i*9,0,1.75)
    tray -= rect(i*19.5,0,3,8)
tray = slab(tray,0,6)
for i in signs:
    tray -= pin(i*9,0,2.5,3.6,4)
assert tray.volume() > 0
tray = M(tray.to_mesh())
flat = frame.to_mesh()
verts = flat.vert_properties.copy()
verts[:,1:] *= -1
plate = M(Mesh(verts,flat.tri_verts.copy())) + tray.translate((0,86,0))
print(plate.bounding_box())
assert np.allclose(plate.bounding_box(),(-96.55,-96.55,0,96.55,104,58),atol=.1)

def geometry(solid):
    mesh = solid.to_mesh()
    return mesh.vert_properties[:,:3], mesh.tri_verts

def export(solid, name, count):
    assert len(solid.decompose()) == count
    vertices, faces = geometry(solid)
    points = vertices[faces]
    a,b,c = points.transpose(1,0,2)
    normals = np.cross(b-a,c-a)
    lengths = np.linalg.norm(normals,axis=1)
    assert lengths.min()>0
    edges = np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]])
    assert np.all(np.unique(np.sort(edges),axis=0,return_counts=True)[1]==2)
    data = np.zeros(len(faces),dtype=[('n','<3f4'),('v','<9f4'),('attr','<u2')])
    data['n'] = normals/lengths[:,None]
    data['v'] = points.reshape(-1,9)
    print(name, np.ptp(vertices,axis=0), solid.volume()/1000, 'cm3')
    (out/name).write_bytes(b'Mouseworks B'.ljust(80,b' ')+len(data).to_bytes(4,'little')+data.tobytes())

export(plate,'Mouseworks-B-print.stl',2)
export(tray,'Mouseworks-B-tray.stl',1)
parts = []
def add(key, color, shape):
    v,f = geometry(shape)
    assert len(f) and abs(v).max()<150, (key,shape.bounding_box())
    parts.append([key,color,np.round(v.astype(float),4).flatten().tolist(),f.flatten().tolist()])

add('Frame',0x354858,frame)
add('GPS',0x354858,tray.translate((0,-54,80)))
for i in signs:
    add('GPS',0xc5ccce,pin(i*9,-54,0,3,80))
    add('GPS',0x73808b,pin(i*9,-54,82.5,3,2.5))
add('GPS',0xf1bd49,slab(rect(0,-54,34,28,3),87,11))
add('GPS',0xffe6a8,slab(rect(0,-54,23,23),98,.2))
for x,y in stack:
    add('Stack hardware',0xbac5cb,pin(x,y,0,1.5,26))
    add('Stack hardware',0x151c23,pin(x,y,0,3,5))
    add('Stack hardware',0x151c23,pin(x,y,13,3,2.5))
    add('Stack hardware',0x88969e,pin(x,y,23.3,3,2.7))
for key,w,h,z,color in [('ESC',45.6,44,5,0x175951),('Flight controller',41.6,39.4,15.5,0x138a80)]:
    board = rect(0,0,w,h,3)
    for x,y in stack:
        board -= circle(x,y,2)
    add(key,color,slab(board,z,2))
    for i in signs:
        for j in signs:
            add(key,0x26323b,slab(rect(i*6,j*7,9,10),z+2,4))
            add(key,0xe6aa52,slab(rect(i*(w/2-3),j*5,4,8),z+2,.3))
    if key=='Flight controller':
        add(key,0xdce2e6,slab(rect(0,17,10,5),z+2,3))
for x,y in centers:
    add('Motors',0x192731,pin(x,y,0,13.75,6)+pin(x,y,6,11,6)+pin(x,y,12,13.75,5))
    add('Motors',0xcd7847,pin(x,y,6,11.5,6)-pin(x,y,6,11,6))
    add('Motors',0xb0bdc7,pin(x,y,17,2.5,16.2))
    add('Props',0xb5c1ce,pin(x,y,24,4,5))
    prop = circle(0,0,6.6)
    for angle in (0,120,240):
        prop += (circle(6,0,4)+circle(48,5,7)+circle(60,2,3)).hull().rotate(angle)
    add('Props',0x6cc7db,slab(prop.translate((x,y)),17,7))
    sweep = pin(x,y,17,63.5,7)
    assert (sweep ^ frame).volume()==0
    assert min((x-i*9)**2+(y+54)**2 for i in signs) > (63.5+3)**2
    assert (abs(x)-22.8)**2+(abs(y)-22)**2 > 63.5**2
    add('Sweep',0x66c2e0,sweep)

add('Battery',0xdf673d,slab(rect(0,0,42,90,4),-51,40))
add('Battery',0x8798a1,slab(rect(0,0,42,90,3),-11,5))
for j in signs:
    band = M.cube((51,16,54),center=True)-M.cube((49,18,52),center=True)
    add('Straps',0x182531,band.translate((0,j*31,-25)))
for key,x,w,h,d,color in [('ESP32',-40,27.9,54.4,14,0x2372af),('Receiver',40,26.2,47,15,0x9363ab)]:
    add(key,color,slab(rect(x,0,w,h,2),-8-d,d))
add('ESP32',0xcbd2d6,slab(rect(-40,-8,18,19),-23,1))
add('ESP32',0xcbd2d6,slab(rect(-40,26,9,5),-23,1))
for i in range(6):
    add('Receiver',0xebc173,slab(rect(32+i*3,16,2,10,.4),-24,1))
add('Regulator',0x76aa5e,slab(rect(36,0,13,18),2,3.5))
add('Capacitor',0xe2b94c,pin(-36,0,2,6.5,20))
for x,y in centers:
    assert (abs(x)-42.5)**2+(abs(y)-9)**2 > 63.5**2
assert 2*abs(centers[0][0]) > 127+25
template = Path(__file__).with_name('assembly.html').read_text(encoding='utf8')
bundle = lib/'package'
script = '/*'+(bundle/'LICENSE').read_text(encoding='utf8')+'*/\n'+(bundle/'build/three.min.js').read_text(encoding='utf8')
(root/'Mouseworks-B.html').write_text(template.replace('LIBRARY',script).replace('GEOMETRY',json.dumps(parts,separators=(',',':'))),encoding='utf8')
