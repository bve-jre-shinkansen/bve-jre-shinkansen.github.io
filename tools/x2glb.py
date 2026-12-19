"""Convert BVE (DirectX text .x) train structures to one binary glTF (.glb) for the website.

Usage:
  python tools/x2glb.py <output.glb> <car.x>[:z_offset] [<car.x>:z_offset ...] [--max-tex 1024]

  z_offset is metres along the track in BVE coordinates (e.g. E223-0.x:0 E226-100.x:-25).

- Reads the top-level Mesh with MeshMaterialList, MeshNormals and MeshTextureCoords.
- DirectX is left-handed: z is flipped and the winding reversed for glTF.
- Cut-out textures (bogies, wheels) use alphaMode MASK; mostly semi-transparent ones and translucent material colours use BLEND. Large textures are downscaled (--max-tex).
Input files are only read.
"""
import re, sys, os
import numpy as np
from PIL import Image
import trimesh
from trimesh.visual.material import PBRMaterial
from trimesh.visual import TextureVisuals

NUM = re.compile(r'-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?')
nums = lambda s: [float(x) for x in NUM.findall(s)]


def block(s, name, start=0):
    i = s.index(name, start)
    j = s.index('{', i) + 1
    d, k = 1, j
    while d:
        c = s[k]
        if c == '{': d += 1
        elif c == '}': d -= 1
        k += 1
    return s[j:k - 1]


def read_faces(toks, p, n):
    out = []
    for _ in range(n):
        c = int(toks[p]); out.append([int(t) for t in toks[p + 1:p + 1 + c]]); p += 1 + c
    return out, p


def convert(src, zoff, scene, texcache, maxt, tag):
    base = os.path.dirname(src)
    text = open(src, encoding='cp932', errors='replace').read()
    mesh = block(text, '\nMesh ')
    head = mesh.split('MeshMaterialList')[0]
    toks = nums(head)
    nv = int(toks[0]); V = np.array(toks[1:1 + nv * 3]).reshape(nv, 3)
    nf = int(toks[1 + nv * 3]); faces, _ = read_faces(toks, 2 + nv * 3, nf)

    ml = block(mesh, 'MeshMaterialList')
    mt = nums(ml.split('Material')[0])
    nmat, nfi = int(mt[0]), int(mt[1]); fmat = [int(x) for x in mt[2:2 + nfi]]
    fmat += [fmat[-1]] * (nf - len(fmat))
    mats = []
    for m in re.finditer(r'Material\s*\{', ml):
        b = block(ml, 'Material', m.start())
        t = re.search(r'"([^"]+)"', b)
        v = nums(b.split('TextureFilename')[0])
        mats.append({'rgba': v[0:4], 'emis': v[8:11] if len(v) >= 11 else [0, 0, 0], 'tex': t.group(1) if t else None})

    tc = nums(block(mesh, 'MeshTextureCoords'))
    UV = np.array(tc[1:1 + nv * 2]).reshape(nv, 2) if tc and int(tc[0]) == nv else np.zeros((nv, 2))

    N = None; nfaces = None
    if 'MeshNormals' in mesh:
        nt = nums(block(mesh, 'MeshNormals'))
        nn = int(nt[0]); N = np.array(nt[1:1 + nn * 3]).reshape(nn, 3)
        nfaces, _ = read_faces(nt, 2 + nn * 3, int(nt[1 + nn * 3]))
        N = N * np.array([1, 1, -1])

    V = V + np.array([0, 0, zoff])
    V = V * np.array([1, 1, -1])

    def tex(name):
        if name in texcache: return texcache[name]
        path = os.path.join(base, name)
        if not os.path.exists(path):
            texcache[name] = None; return None
        im = Image.open(path).convert('RGBA')
        if max(im.size) > maxt:
            r = maxt / max(im.size); im = im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)
        a = np.asarray(im)[:, :, 3]
        # None: opaque / 'MASK': cut-out (bogies, wheels, body edges) / 'BLEND': mostly semi-transparent (LED glass etc.)
        mode = None if a.min() >= 250 else ('BLEND' if ((a > 10) & (a < 245)).mean() > 0.3 else 'MASK')
        texcache[name] = (im if mode else im.convert('RGB'), mode)
        return texcache[name]

    for mi, m in enumerate(mats):
        idx = [i for i in range(nf) if fmat[i] == mi]
        if not idx: continue
        key = {}; pos = []; uvs = []; nor = []; tris = []
        def corner(vi, ni):
            k = (vi, ni)
            if k not in key:
                key[k] = len(pos); pos.append(V[vi]); u = UV[vi]; uvs.append([u[0], 1 - u[1]])
                nor.append(N[ni] if ni is not None else [0, 0, 0])
            return key[k]
        for fi in idx:
            f = faces[fi]; nfc = nfaces[fi] if nfaces else [None] * len(f)
            cs = [corner(f[k], nfc[k]) for k in range(len(f))]
            for k in range(1, len(cs) - 1):
                tris.append([cs[0], cs[k + 1], cs[k]])
        rgba = [float(c) for c in m['rgba']]
        tx = tex(m['tex']) if m['tex'] else None
        mat = PBRMaterial(name=f'{tag}m{mi}', baseColorFactor=[int(c * 255) for c in rgba], metallicFactor=0.0,
                          roughnessFactor=0.55, baseColorTexture=tx[0] if tx else None, doubleSided=True,
                          alphaMode=('BLEND' if rgba[3] < 0.99 else (tx[1] if tx and tx[1] else 'OPAQUE')),
                          alphaCutoff=0.5)
        if any(c > 0.5 for c in m['emis']):
            mat.emissiveFactor = [1.0, 1.0, 1.0]; mat.emissiveTexture = tx[0] if tx else None
        kw = {'vertex_normals': np.array(nor)} if N is not None else {}
        tm = trimesh.Trimesh(vertices=np.array(pos), faces=np.array(tris), process=False,
                             visual=TextureVisuals(uv=np.array(uvs), material=mat), **kw)
        scene.add_geometry(tm, geom_name=f'{tag}_m{mi}_{m["tex"] or "color"}')
    return nmat, nf


def main():
    args = sys.argv[1:]
    maxt = 1024
    if '--max-tex' in args:
        i = args.index('--max-tex'); maxt = int(args[i + 1]); del args[i:i + 2]
    dst, cars = args[0], args[1:]
    scene = trimesh.Scene()
    for i, c in enumerate(cars):
        path, _, z = c.rpartition(':') if c.count(':') and not c.endswith('.x') else (c, '', '0')
        nmat, nf = convert(path, float(z or 0), scene, {}, maxt, f'car{i + 1}')
        print(f'{os.path.basename(path)}: materials {nmat}, faces {nf}, z {z or 0}')
    open(dst, 'wb').write(scene.export(file_type='glb'))
    print(f'{dst}: {os.path.getsize(dst) / 1024:.0f} KB, bounds {np.round(scene.bounds, 2).tolist()}')


if __name__ == '__main__':
    main()
