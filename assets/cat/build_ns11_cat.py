"""
Build rigged & animated NS11 Silver-Shaded British Shorthair Cat GLB for PRIMEBOT-TRACE Phase 03.

Provenance & License:
  - Base static standing mesh: `british-shorthair-source.glb` (Mint British Shorthair Cat, CC0 1.0,
    SHA-256: 0ed575b4dd1f3396cc04a83d82b4a1ab3e73f7c912f4653dd91a8a396c5a5db2)
  - Sculpt refinement, 2K NS11 silver-shaded PBR maps (pure white undercoat + dorsal/tail charcoal
    tipping without tabby bars), emerald-green wet-cornea eyes, 29-bone quadruped armature, smooth
    vertex skinning, and 6 baked animations (Idle_Breathe, Blink, LookAround, TailWag, Walk, Sit):
    procedurally authored in Blender 5.3 for PRIMEBOT-TRACE.
"""
import bpy
import bmesh
import math
import os
import sys
import numpy as np
from mathutils import Vector, Euler

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SRC = r"D:\Projects\Software\game\shadow-bureau-room17\art\mixian\british-shorthair-source.glb"
SRC_GLB = sys.argv[sys.argv.index("--src") + 1] if "--src" in sys.argv else DEFAULT_SRC
OUT_GLB = os.path.join(SCRIPT_DIR, "ns11_silver_cat.glb")
TEX_TMP = os.path.join(SCRIPT_DIR, "_tmp_tex")
os.makedirs(TEX_TMP, exist_ok=True)

preview_dir = sys.argv[sys.argv.index("--preview") + 1] if "--preview" in sys.argv else None
if preview_dir:
    os.makedirs(preview_dir, exist_ok=True)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def value_noise_2d(u, v, seed=17):
    ix = np.floor(u).astype(np.int64)
    iy = np.floor(v).astype(np.int64)
    fx = (u - ix).astype(np.float32)
    fy = (v - iy).astype(np.float32)
    fx = fx * fx * (3.0 - 2.0 * fx)
    fy = fy * fy * (3.0 - 2.0 * fy)
    with np.errstate(over="ignore"):
        def h(x, y):
            n = (
                x.astype(np.uint32) * np.uint32(374761393)
                + y.astype(np.uint32) * np.uint32(668265263)
                + np.uint32(seed) * np.uint32(1442695041)
            )
            n = (n ^ (n >> np.uint32(13))) * np.uint32(1274126177)
            n = n ^ (n >> np.uint32(16))
            return (n & np.uint32(0xFFFF)).astype(np.float32) * (1.0 / 65535.0)
        a, b = h(ix, iy), h(ix + 1, iy)
        c, d = h(ix, iy + 1), h(ix + 1, iy + 1)
    return (a * (1.0 - fx) + b * fx) * (1.0 - fy) + (c * (1.0 - fx) + d * fx) * fy


def fbm_2d(u, v, octaves=4, seed=17):
    total = np.zeros_like(u, dtype=np.float32)
    amp, freq, norm = 0.5, 1.0, 0.0
    for o in range(octaves):
        total += amp * value_noise_2d(u * freq, v * freq, seed + o * 31)
        norm += amp
        amp *= 0.5
        freq *= 2.08
    return total / norm


def rasterize_3d_attrs_to_uv(mesh, res=2048):
    pos_map = np.zeros((res, res, 3), dtype=np.float32)
    nrm_map = np.zeros((res, res, 3), dtype=np.float32)
    mask = np.zeros((res, res), dtype=np.bool_)
    uv_layer = mesh.uv_layers.active.data
    verts = mesh.vertices

    for poly in mesh.polygons:
        lis = poly.loop_indices
        if len(lis) < 3:
            continue
        for k in range(1, len(lis) - 1):
            l0, l1, l2 = lis[0], lis[k], lis[k + 1]
            uv0, uv1, uv2 = uv_layer[l0].uv, uv_layer[l1].uv, uv_layer[l2].uv
            v0 = verts[mesh.loops[l0].vertex_index]
            v1 = verts[mesh.loops[l1].vertex_index]
            v2 = verts[mesh.loops[l2].vertex_index]

            x0, y0 = uv0.x * (res - 1), uv0.y * (res - 1)
            x1, y1 = uv1.x * (res - 1), uv1.y * (res - 1)
            x2, y2 = uv2.x * (res - 1), uv2.y * (res - 1)

            minx, maxx = max(0, int(math.floor(min(x0, x1, x2)))), min(res - 1, int(math.ceil(max(x0, x1, x2))))
            miny, maxy = max(0, int(math.floor(min(y0, y1, y2)))), min(res - 1, int(math.ceil(max(y0, y1, y2))))
            if maxx < minx or maxy < miny:
                continue
            denom = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(denom) < 1e-8:
                continue
            inv_d = 1.0 / denom
            gx, gy = np.meshgrid(
                np.arange(minx, maxx + 1, dtype=np.float32),
                np.arange(miny, maxy + 1, dtype=np.float32),
            )
            w0 = ((y1 - y2) * (gx - x2) + (x2 - x1) * (gy - y2)) * inv_d
            w1 = ((y2 - y0) * (gx - x2) + (x0 - x2) * (gy - y2)) * inv_d
            w2 = 1.0 - w0 - w1
            inside = (w0 >= -0.015) & (w1 >= -0.015) & (w2 >= -0.015)
            if not np.any(inside):
                continue

            p0, p1, p2 = (np.array(v.co[:], dtype=np.float32) for v in (v0, v1, v2))
            n0, n1, n2 = (np.array(v.normal[:], dtype=np.float32) for v in (v0, v1, v2))
            sl_y, sl_x = slice(miny, maxy + 1), slice(minx, maxx + 1)
            ww0, ww1, ww2 = w0[inside][:, None], w1[inside][:, None], w2[inside][:, None]
            pos_map[sl_y, sl_x][inside] = ww0 * p0 + ww1 * p1 + ww2 * p2
            nrm_map[sl_y, sl_x][inside] = ww0 * n0 + ww1 * n1 + ww2 * n2
            mask[sl_y, sl_x][inside] = True

    for _ in range(7):
        empty = ~mask
        if not np.any(empty):
            break
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            sm = np.roll(np.roll(mask, dy, axis=0), dx, axis=1)
            fill = empty & sm
            if np.any(fill):
                pos_map[fill] = np.roll(np.roll(pos_map, dy, axis=0), dx, axis=1)[fill]
                nrm_map[fill] = np.roll(np.roll(nrm_map, dy, axis=0), dx, axis=1)[fill]
                mask[fill] = True
                empty = ~mask

    nlen = np.linalg.norm(nrm_map, axis=-1, keepdims=True)
    nrm_map = np.where(nlen > 1e-5, nrm_map / np.maximum(nlen, 1e-5), np.array([0, 0, 1], dtype=np.float32))
    return pos_map, nrm_map


def build_ns11_textures(pos_map, nrm_map, res=2048):
    """
    Authentic British Shorthair NS11 (Black Silver Shaded):
    Pure snowy-white undercoat with smooth, even charcoal-black hair-tip mantle across the crown,
    dorsal spine, upper flanks, and dorsal tail ridge — explicitly AVOIDING obvious tabby stripes!
    """
    x, y, z = pos_map[..., 0], pos_map[..., 1], pos_map[..., 2]
    nx, ny, nz = nrm_map[..., 0], nrm_map[..., 1], nrm_map[..., 2]

    face_mask = smoothstep(-0.54, -0.78, y) * smoothstep(0.08, 0.30, z)
    ang = np.arctan2(z - 0.37, x)
    rad = np.hypot(x, z - 0.37)

    face_f1 = fbm_2d(ang * 58.0, rad * 18.0, octaves=3, seed=73)
    face_f2 = value_noise_2d(ang * 150.0, rad * 46.0, seed=107)
    body_f1 = fbm_2d(x * 82.0 + np.sin(y * 12.0) * 1.4, y * 14.0 + z * 9.0, octaves=3, seed=29)
    body_f2 = value_noise_2d(x * 205.0 + np.sin(z * 24.0) * 2.0, y * 32.0 + z * 22.0, seed=91)
    clump = fbm_2d(x * 16.0, y * 10.0 + z * 8.0, octaves=3, seed=53)

    strand = np.clip(
        (1.0 - face_mask) * (0.50 * body_f1 + 0.50 * body_f2)
        + face_mask * (0.50 * face_f1 + 0.50 * face_f2),
        0.0,
        1.0,
    )
    sharp_strand = np.clip((strand - 0.5) * 1.50 + 0.5, 0.0, 1.0)

    # Pure luminous silvery-white NS11 base undercoat (cleaner white than tabby!)
    undercoat = np.empty((res, res, 3), dtype=np.float32)
    undercoat[..., 0] = 0.89 + 0.11 * sharp_strand - 0.03 * clump
    undercoat[..., 1] = 0.89 + 0.11 * sharp_strand - 0.03 * clump
    undercoat[..., 2] = 0.885 + 0.105 * sharp_strand - 0.028 * clump

    # Smooth NS11 shaded silver mantle: strongest along spine & dorsal tail, fading smoothly down flanks to pure white belly/legs
    dorsal = smoothstep(-0.16, 0.30, z) * smoothstep(-0.74, -0.34, y) * (1.0 - smoothstep(0.56, 0.78, y))
    dorsal *= smoothstep(-0.22, 0.55, nz)
    upper_flank = (
        smoothstep(-0.34, 0.14, z)
        * smoothstep(0.06, 0.24, np.abs(x))
        * smoothstep(-0.52, -0.20, y)
        * (1.0 - smoothstep(0.54, 0.74, y))
    )
    # Soft even crown shading (NO heavy M-tabby bars — just subtle natural NS11 forehead silver mist!)
    crown = smoothstep(-0.46, -0.78, y) * smoothstep(0.46, 0.66, z) * (0.7 + 0.3 * clump)
    ear_outer = smoothstep(0.50, 0.66, z) * smoothstep(0.08, 0.22, np.abs(x)) * smoothstep(-0.20, 0.38, ny)
    # Dorsal tail charcoal shading (smooth gradient down upper tail & dark tip, NO tabby rings!)
    tail_dorsal = smoothstep(0.54, 0.64, y) * smoothstep(-0.15, 0.55, nz)
    tail_tip = smoothstep(0.84, 0.94, y)

    # Keep muzzle, cheeks, chin, chest, belly, and all 4 legs clean luminous white!
    white_keep = np.clip(
        smoothstep(-0.48, -0.82, y) * (1.0 - smoothstep(0.36, 0.48, z))
        + (1.0 - smoothstep(-0.46, -0.26, z)) * 0.92,
        0.0,
        1.0,
    )

    tip_strength = (
        dorsal * (0.62 + 0.16 * clump)
        + upper_flank * (0.34 + 0.12 * clump)
        + crown * 0.36
        + ear_outer * 0.52
        + tail_dorsal * 0.66
        + tail_tip * 0.80
    )
    tip_mask = np.clip(tip_strength * (0.30 + 0.70 * sharp_strand) * (1.0 - 0.92 * white_keep), 0.0, 0.86)

    charcoal = np.array([0.20, 0.21, 0.23], dtype=np.float32)
    albedo = undercoat * (1.0 - tip_mask[..., None]) + charcoal * tip_mask[..., None]

    # Soft blush-pink inner ear concavity
    inner_ear = (
        smoothstep(0.52, 0.62, z)
        * (1.0 - smoothstep(0.67, 0.72, z))
        * smoothstep(0.11, 0.17, np.abs(x))
        * (1.0 - smoothstep(0.22, 0.27, np.abs(x)))
        * smoothstep(-0.15, -0.58, ny)
        * smoothstep(-0.56, -0.70, y)
    )
    pink_ear = np.array([0.84, 0.67, 0.66], dtype=np.float32)
    albedo = albedo * (1.0 - 0.62 * inner_ear[..., None]) + pink_ear * (0.62 * inner_ear[..., None])

    # Brick-rose triangular NS11 nose leather with crisp dark black liner & philtrum
    nz_rel = (z - 0.366) / 0.019
    nx_width = 0.029 * np.clip(0.62 + 0.42 * nz_rel, 0.32, 1.12)
    nose_d = np.hypot(x / nx_width, nz_rel)
    nose_front = smoothstep(-0.89, -0.928, y)
    nose_fill = nose_front * (1.0 - smoothstep(0.66, 0.95, nose_d))
    nose_rim = nose_front * smoothstep(0.64, 0.88, nose_d) * (1.0 - smoothstep(0.95, 1.20, nose_d))
    philtrum = (
        smoothstep(-0.89, -0.925, y)
        * np.exp(-((x / 0.0042) ** 2))
        * smoothstep(0.304, 0.322, z)
        * (1.0 - smoothstep(0.342, 0.356, z))
    )
    mouth_z = 0.306 + 0.018 * (1.0 - np.exp(-((np.abs(x) / 0.036) ** 2)))
    mouth_line = (
        smoothstep(-0.88, -0.92, y)
        * np.exp(-(((z - mouth_z) / 0.0042) ** 2))
        * (1.0 - smoothstep(0.042, 0.068, np.abs(x)))
    )
    rose_nose = np.array([0.76, 0.46, 0.43], dtype=np.float32)
    dark_liner = np.array([0.11, 0.10, 0.11], dtype=np.float32)
    albedo = albedo * (1.0 - 0.94 * nose_fill[..., None]) + rose_nose * (0.94 * nose_fill[..., None])
    liner_mask = np.clip(nose_rim * 0.92 + philtrum * 0.68 + mouth_line * 0.62, 0.0, 0.90)
    albedo = albedo * (1.0 - liner_mask[..., None]) + dark_liner * liner_mask[..., None]

    # Tight socket shadow strictly inside eye opening behind the 3D eyeliner rim
    for ex, ez in ((0.0865, 0.428), (-0.0885, 0.428)):
        ed = np.hypot((x - ex) / 0.044, (z - ez) / 0.036)
        socket_front = smoothstep(-0.835, -0.865, y) * smoothstep(0.398, 0.415, z)
        eyeliner = socket_front * (1.0 - smoothstep(0.80, 1.00, ed))
        albedo = albedo * (1.0 - 0.85 * eyeliner[..., None]) + dark_liner * (0.85 * eyeliner[..., None])

    # Subtle paw-toe creases
    for px_c in (-0.125, 0.125):
        for toe_dx in (-0.024, 0.0, 0.024):
            toe_d = np.abs(x - (px_c + toe_dx))
            toe_line = (
                smoothstep(-0.46, -0.50, y)
                * (1.0 - smoothstep(-0.68, -0.62, z))
                * np.exp(-((toe_d / 0.0040) ** 2))
            )
            albedo = albedo * (1.0 - 0.26 * toe_line[..., None]) + charcoal * (0.26 * toe_line[..., None])

    ao = np.ones((res, res), dtype=np.float32)
    ao *= 0.85 + 0.15 * smoothstep(-0.68, -0.35, z)
    ao *= 0.89 + 0.11 * smoothstep(-0.85, 0.25, nz)
    albedo = np.clip(albedo * (0.88 + 0.12 * ao[..., None]), 0.0, 1.0)

    # Pure 1K directional fur normal map
    ds = strand[::2, ::2]
    gy, gx = np.gradient(ds)
    norm_1k = np.empty((res // 2, res // 2, 3), dtype=np.float32)
    nx_f, ny_f = -gx * 3.6, -gy * 3.6
    nz_f = np.ones_like(nx_f)
    nl = np.sqrt(nx_f * nx_f + ny_f * ny_f + nz_f * nz_f)
    norm_1k[..., 0] = np.clip((nx_f / nl) * 0.5 + 0.5, 0.0, 1.0)
    norm_1k[..., 1] = np.clip((ny_f / nl) * 0.5 + 0.5, 0.0, 1.0)
    norm_1k[..., 2] = np.clip((nz_f / nl) * 0.5 + 0.5, 0.0, 1.0)

    ao_1k = ao[::2, ::2]
    nose_1k = nose_fill[::2, ::2]
    orm_1k = np.zeros((res // 2, res // 2, 3), dtype=np.float32)
    orm_1k[..., 0] = np.clip(ao_1k, 0.60, 1.0)
    rough = 0.83 + 0.11 * (1.0 - ds)
    rough = rough * (1.0 - nose_1k) + 0.44 * nose_1k
    orm_1k[..., 1] = np.clip(rough, 0.42, 0.96)
    orm_1k[..., 2] = 0.0
    return albedo, norm_1k, orm_1k


def build_emerald_iris_texture(res=512):
    """Authentic soulful NS11 sage-emerald iris: large centered round-oval pupil, muted olive-emerald stroma,
    soft upper-lid shadow, dark charcoal limbal ring, and subtle window catchlight."""
    yy, xx = np.meshgrid(np.linspace(-1.0, 1.0, res), np.linspace(-1.0, 1.0, res))
    # Slightly lift pupil center (+0.04 in yy) so the cat gazes warmly forward instead of downward
    yc = yy - 0.04
    r = np.hypot(xx, yc)
    ang = np.arctan2(yc, xx)
    tex = 0.55 * fbm_2d(ang * 24.0, r * 12.0, octaves=3, seed=41) + 0.45 * value_noise_2d(ang * 64.0, r * 28.0, seed=83)

    # Large soulful indoor cat pupil (round-oval, ~58% of iris diameter — cute & natural, never creepy!)
    pupil = 1.0 - smoothstep(0.90, 1.03, np.hypot(xx / 0.50, yc / 0.56))
    # Muted natural olive-sage-emerald palette (stored as sRGB-ready values, never neon green!)
    inner_col = np.array([0.46, 0.54, 0.36], dtype=np.float32)   # warm sage-olive near pupil
    mid_col = np.array([0.27, 0.38, 0.25], dtype=np.float32)     # calm deep emerald-green
    outer_col = np.array([0.06, 0.09, 0.07], dtype=np.float32)   # rich dark limbal ring
    limbal = smoothstep(0.76, 0.93, r)
    t_mid = smoothstep(0.46, 0.78, r)

    iris = (inner_col * (1.0 - t_mid[..., None]) + mid_col * t_mid[..., None]) * (0.76 + 0.36 * tex[..., None])
    # Soft natural upper-eyelid shadow across top of iris for depth & warmth
    upper_shadow = smoothstep(0.18, 0.88, yy)
    iris *= (1.0 - 0.52 * upper_shadow)[..., None]
    iris = iris * (1.0 - limbal[..., None]) + outer_col * limbal[..., None]
    sclera_dark = smoothstep(0.91, 1.0, r)
    iris = iris * (1.0 - sclera_dark[..., None]) + np.array([0.035, 0.035, 0.04], dtype=np.float32) * sclera_dark[..., None]

    # Deep glossy black pupil
    col = iris * (1.0 - pupil[..., None]) + np.array([0.015, 0.015, 0.02], dtype=np.float32) * pupil[..., None]

    # Subtle soft window catchlight (upper-left) + tiny secondary bounce (lower-right) for lifelike wet cornea
    c1 = np.exp(-((((xx + 0.24) / 0.14) ** 2) + (((yc - 0.26) / 0.12) ** 2))) * 0.85
    c2 = np.exp(-((((xx - 0.22) / 0.07) ** 2) + (((yc + 0.22) / 0.07) ** 2))) * 0.24
    col = col + np.array([0.98, 0.99, 1.0], dtype=np.float32) * np.clip(c1 + c2, 0.0, 0.90)[..., None]
    return np.clip(col, 0.0, 1.0)


def np_to_blender_image(name, rgb, colorspace="sRGB", fmt="PNG"):
    h, w = rgb.shape[:2]
    img = bpy.data.images.new(name, width=w, height=h, alpha=False)
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[..., :3] = np.clip(rgb, 0.0, 1.0)
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    path = os.path.join(TEX_TMP, name + (".jpg" if fmt == "JPEG" else ".png"))
    img.filepath_raw = path
    img.file_format = fmt
    img.save()
    loaded = bpy.data.images.load(path, check_existing=False)
    loaded.name = name + "_packed"
    loaded.colorspace_settings.name = colorspace
    loaded.pack()
    bpy.data.images.remove(img)
    return loaded


def sculpt_standing_ns11(obj):
    """
    Weld UV-seam duplicates, smooth neck crease, sculpt round British Shorthair cheeks & natural
    standing proportions (matching three_views.png), and normalize to real metre scale (height = 0.34 m, paws at Z = 0).
    """
    mesh = obj.data
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    bm.verts.ensure_lookup_table()

    neck_verts = [v for v in bm.verts if -0.74 < v.co.y < -0.44 and -0.18 < v.co.z < 0.24]
    for _ in range(5):
        new_pos = {}
        for v in neck_verts:
            if not v.link_edges:
                continue
            avg = sum((e.other_vert(v).co for e in v.link_edges), Vector((0, 0, 0))) / len(v.link_edges)
            new_pos[v] = v.co.lerp(avg, 0.36)
        for v, p in new_pos.items():
            v.co = p

    for v in bm.verts:
        x, y, z = v.co.x, v.co.y, v.co.z
        # Authentic British Shorthair round cheeks
        cheek = (
            math.exp(-(((abs(x) - 0.165) / 0.115) ** 2))
            * math.exp(-(((y + 0.78) / 0.14) ** 2))
            * math.exp(-(((z - 0.34) / 0.125) ** 2))
        )
        x += math.copysign(0.022 * cheek, x)
        y -= 0.010 * cheek
        # Soften brow ridge
        brow = (
            math.exp(-(((abs(x) - 0.088) / 0.06) ** 2))
            * math.exp(-(((y + 0.87) / 0.07) ** 2))
            * math.exp(-(((z - 0.48) / 0.045) ** 2))
        )
        z += 0.013 * brow
        y += 0.012 * brow
        # Gently soften lower throat pouch
        throat = (
            math.exp(-((x / 0.16) ** 2))
            * math.exp(-(((y + 0.72) / 0.14) ** 2))
            * math.exp(-(((z - 0.16) / 0.09) ** 2))
        )
        y += 0.024 * throat
        z += 0.010 * throat
        # Slight plush tail thickness
        if y > 0.56:
            tt = min(1.0, (y - 0.56) / 0.36)
            x *= 1.0 + 0.14 * tt
        v.co = Vector((x, y, z))

    # Convert to real-world metre scale: paws flat at Z = 0.0, ear tips at Z = 0.34 m!
    zs = [v.co.z for v in bm.verts]
    min_z, max_z = min(zs), max(zs)
    scale = 0.34 / max(1e-5, max_z - min_z)
    for v in bm.verts:
        v.co = Vector((v.co.x * scale, v.co.y * scale, (v.co.z - min_z) * scale))

    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return scale, min_z


def build_eyes_and_whiskers(iris_img, scale, min_z):
    """Build emerald-green glossy eyes, dark eyeliner rims, blinkable eyelids, and tapered white whiskers in metre scale."""
    def to_m(x, y, z):
        return Vector((x * scale, y * scale, (z - min_z) * scale))

    iris_mat = bpy.data.materials.new("NS11EmeraldIris")
    iris_mat.use_nodes = True
    bsdf = iris_mat.node_tree.nodes["Principled BSDF"]
    tn = iris_mat.node_tree.nodes.new("ShaderNodeTexImage")
    tn.image = iris_img
    iris_mat.node_tree.links.new(tn.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.035
    bsdf.inputs["IOR"].default_value = 1.46
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 1.0
        bsdf.inputs["Coat Roughness"].default_value = 0.015

    lid_mat = bpy.data.materials.new("NS11Eyelid")
    lid_mat.use_nodes = True
    lid_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.90, 0.90, 0.89, 1.0)
    lid_mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.88

    liner_mat = bpy.data.materials.new("NS11Eyeliner")
    liner_mat.use_nodes = True
    liner_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.04, 0.04, 0.045, 1.0)
    liner_mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.45

    parts = {}
    # Slightly recessed, well-proportioned British Shorthair eyes (no bulging marble look!)
    radius = 0.0475 * scale
    for side, ex in (("L", 0.0860), ("R", -0.0880)):
        c = to_m(ex, -0.836, 0.415)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=radius, location=c)
        eye = bpy.context.active_object
        eye.name = f"EyeMesh{side}"
        eye.data.materials.append(iris_mat)
        m = eye.data
        uv = m.uv_layers.active.data
        for poly in m.polygons:
            for li in poly.loop_indices:
                co = m.vertices[m.loops[li].vertex_index].co
                uv[li].uv = (
                    max(0.0, min(1.0, 0.5 + (co.x / (radius * 0.86)) * 0.5)),
                    max(0.0, min(1.0, 0.5 + (co.z / (radius * 0.86)) * 0.5)),
                )
            poly.use_smooth = True
        parts[f"Eye{side}"] = eye

        # Slim, flush dark-charcoal inner eyeliner hugging the eye socket (not a protruding thick grey ring!)
        bpy.ops.mesh.primitive_torus_add(
            major_segments=28,
            minor_segments=8,
            major_radius=radius * 0.96,
            minor_radius=0.0026 * scale,
            location=c + Vector((0, -0.009 * scale, 0.001 * scale)),
            rotation=(math.pi / 2, 0, 0),
        )
        rim = bpy.context.active_object
        rim.name = f"Eyeliner{side}"
        rim.scale = (1.00, 0.94, 0.88)
        rim.data.materials.append(liner_mat)
        for p in rim.data.polygons:
            p.use_smooth = True
        parts[f"Eyeliner{side}"] = rim

        bpy.ops.mesh.primitive_uv_sphere_add(segments=22, ring_count=12, radius=radius * 1.035, location=c)
        lid = bpy.context.active_object
        lid.name = f"EyelidMesh{side}"
        bm = bmesh.new()
        bm.from_mesh(lid.data)
        to_del = [v for v in bm.verts if v.co.z < -0.001 * scale or v.co.y > 0.015 * scale]
        bmesh.ops.delete(bm, geom=to_del, context="VERTS")
        bm.to_mesh(lid.data)
        bm.free()
        # Tuck upper eyelid cleanly UP/BACK in rest pose so eyes are 100% wide open at rotation = 0!
        lid.rotation_euler = (-1.15, 0.0, 0.0)
        lid.data.materials.append(lid_mat)
        for p in lid.data.polygons:
            p.use_smooth = True
        parts[f"Eyelid{side}"] = lid

    # Whiskers
    wmat = bpy.data.materials.new("NS11Whiskers")
    wmat.use_nodes = True
    wmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.96, 0.96, 0.97, 1.0)
    wmat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.30
    wmat.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.76

    cd = bpy.data.curves.new("NS11WhiskersCurve", type="CURVE")
    cd.dimensions = "3D"
    cd.bevel_depth = 0.0020 * scale
    cd.bevel_resolution = 1
    cd.resolution_u = 6
    for sgn in (-1.0, 1.0):
        for i in range(5):
            sp = cd.splines.new("BEZIER")
            sp.bezier_points.add(2)
            z0 = 0.346 - i * 0.0095
            y0 = -0.924 + i * 0.004
            x0 = sgn * (0.056 + (i % 2) * 0.009)
            length = 0.25 + (0.045 if i in (1, 2) else 0.0)
            dz = 0.006 - i * 0.018
            pts = [
                (to_m(x0, y0, z0), 1.0),
                (to_m(x0 + sgn * length * 0.55, y0 + 0.040, z0 + dz * 0.45), 0.62),
                (to_m(x0 + sgn * length, y0 + 0.115, z0 + dz - 0.028), 0.12),
            ]
            for bp, (co, rad_v) in zip(sp.bezier_points, pts):
                bp.co = co
                bp.radius = rad_v
                bp.handle_left_type = "AUTO"
                bp.handle_right_type = "AUTO"
    w_obj = bpy.data.objects.new("NS11Whiskers", cd)
    bpy.context.collection.objects.link(w_obj)
    bpy.context.view_layer.objects.active = w_obj
    w_obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    w_obj = bpy.context.active_object
    w_obj.data.materials.append(wmat)
    w_obj.select_set(False)
    parts["Whiskers"] = w_obj
    return parts


def build_quadruped_armature(scale, min_z):
    """
    Build 27-bone quadruped cat skeleton matching Issue #1 Phase 1 requirements:
    Root, Pelvis, Spine, Chest, Neck, Head, EarL/R, EyeL/R, EyelidL/R,
    ScapulaL/R -> UpperArmL/R -> ForearmL/R -> PawL/R,
    ThighL/R -> ShinL/R -> HindPawL/R,
    Tail1 -> Tail2 -> Tail3.
    """
    def p(x, y, z):
        return Vector((x * scale, y * scale, (z - min_z) * scale))

    arm_data = bpy.data.armatures.new("NS11CatRig")
    arm_obj = bpy.data.objects.new("NS11CatRig", arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones

    def add_bone(name, head, tail, parent=None, connected=False):
        b = eb.new(name)
        b.head = head
        b.tail = tail
        if parent is not None:
            b.parent = parent
            b.use_connect = connected
        return b

    root = add_bone("Root", p(0, 0, -0.7233), p(0, -0.15, -0.7233))
    pelvis = add_bone("Pelvis", p(0, 0.30, -0.04), p(0, 0.08, -0.02), root)
    spine = add_bone("Spine", p(0, 0.08, -0.02), p(0, -0.18, 0.02), pelvis, True)
    chest = add_bone("Chest", p(0, -0.18, 0.02), p(0, -0.45, 0.08), spine, True)
    neck = add_bone("Neck", p(0, -0.45, 0.08), p(0, -0.62, 0.28), chest, True)
    head = add_bone("Head", p(0, -0.62, 0.28), p(0, -0.88, 0.38), neck, True)

    # Ears, Eyes, Eyelids
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        add_bone(f"Ear{side}", p(sgn * 0.16, -0.68, 0.54), p(sgn * 0.24, -0.68, 0.72), head)
        ex = 0.0865 if side == "L" else -0.0885
        add_bone(f"Eye{side}", p(ex, -0.848, 0.422), p(ex, -0.92, 0.422), head)
        add_bone(f"Eyelid{side}", p(ex, -0.848, 0.422), p(ex, -0.91, 0.445), head)

        # Front limbs with Scapula
        scap = add_bone(f"Scapula{side}", p(sgn * 0.12, -0.34, 0.14), p(sgn * 0.14, -0.42, -0.08), chest)
        uarm = add_bone(f"UpperArm{side}", p(sgn * 0.14, -0.42, -0.08), p(sgn * 0.13, -0.38, -0.36), scap, True)
        farm = add_bone(f"Forearm{side}", p(sgn * 0.13, -0.38, -0.36), p(sgn * 0.13, -0.42, -0.66), uarm, True)
        add_bone(f"Paw{side}", p(sgn * 0.13, -0.42, -0.66), p(sgn * 0.13, -0.52, -0.71), farm, True)

        # Hind limbs
        thigh = add_bone(f"Thigh{side}", p(sgn * 0.14, 0.32, -0.06), p(sgn * 0.14, 0.26, -0.36), pelvis)
        shin = add_bone(f"Shin{side}", p(sgn * 0.14, 0.26, -0.36), p(sgn * 0.13, 0.35, -0.66), thigh, True)
        add_bone(f"HindPaw{side}", p(sgn * 0.13, 0.35, -0.66), p(sgn * 0.13, 0.24, -0.71), shin, True)

    # 3-segment tail
    t1 = add_bone("Tail1", p(0, 0.56, -0.06), p(0, 0.70, -0.09), pelvis)
    t2 = add_bone("Tail2", p(0, 0.70, -0.09), p(0, 0.83, -0.11), t1, True)
    add_bone("Tail3", p(0, 0.83, -0.11), p(0, 0.95, -0.10), t2, True)

    bpy.ops.object.mode_set(mode="OBJECT")
    return arm_obj


def skin_cat_to_armature(body_obj, parts, arm_obj):
    """
    Assign smooth anatomical skin weights (<= 4 influences per vertex for WebGL/glTF) to body_obj,
    and bone-parent eyes, eyelids, eyeliner rims, and whiskers directly to their bones.
    """
    # Collect bone segment geometry (head, tail) in world space for smooth capsule-distance skinning
    deform_bones = [
        b.name for b in arm_obj.data.bones
        if b.name not in ("Root", "EyeL", "EyeR", "EyelidL", "EyelidR")
    ]
    segs = []
    for name in deform_bones:
        b = arm_obj.data.bones[name]
        segs.append((name, b.head_local.copy(), b.tail_local.copy()))

    body_obj.vertex_groups.clear()
    vgs = {name: body_obj.vertex_groups.new(name=name) for name in deform_bones}

    mesh = body_obj.data
    # Limb/region radii & sharpness tuned so legs never grab torso and ears never grab cheeks
    for v in mesh.vertices:
        co = v.co
        weights = {}
        for name, a, b in segs:
            ab = b - a
            ab_len2 = ab.length_squared
            t = max(0.0, min(1.0, (co - a).dot(ab) / max(1e-8, ab_len2)))
            closest = a + ab * t
            d = (co - closest).length

            # Regional bias to keep left/right limbs cleanly separated
            if name.endswith("L") and co.x < -0.005:
                d += 0.12
            elif name.endswith("R") and co.x > 0.005:
                d += 0.12
            if name.startswith(("Paw", "Forearm", "UpperArm", "Scapula")) and co.y > 0.0:
                d += 0.10
            if name.startswith(("HindPaw", "Shin", "Thigh")) and co.y < -0.02:
                d += 0.10
            if name.startswith("Tail") and co.y < 0.11:
                d += 0.15
            if name.startswith("Ear") and co.z < 0.27:
                d += 0.12

            sigma = 0.024 if name.startswith(("Ear", "Paw", "HindPaw", "Tail")) else (0.065 if name in ("Pelvis", "Spine", "Chest") else 0.052)
            w = math.exp(-((d / sigma) ** 2))
            if w > 1e-4:
                weights[name] = w

        # Keep top 4 weights and normalize
        top = sorted(weights.items(), key=lambda kv: kv[1], reverse=True)[:4]
        total = sum(w for _, w in top)
        if total <= 1e-6:
            vgs["Spine"].add([v.index], 1.0, "REPLACE")
        else:
            for name, w in top:
                vgs[name].add([v.index], w / total, "REPLACE")

    body_obj.parent = arm_obj
    mod = body_obj.modifiers.new("Armature", "ARMATURE")
    mod.object = arm_obj

    # Bone-parent facial accessories to exact bones so blinking, eye-look, and head-turns stay locked!
    bone_map = {
        "EyeL": "EyeL",
        "EyeR": "EyeR",
        "EyelidL": "EyelidL",
        "EyelidR": "EyelidR",
        "EyelinerL": "Head",
        "EyelinerR": "Head",
        "Whiskers": "Head",
    }
    for key, bname in bone_map.items():
        o = parts[key]
        world_mat = o.matrix_world.copy()
        o.parent = arm_obj
        o.parent_type = "BONE"
        o.parent_bone = bname
        o.matrix_world = world_mat


def create_animations(arm_obj):
    """
    Create and push 6 clean NLA animation clips onto NS11CatRig (24 fps):
    1. Idle_Breathe (96 frames / 4.0s)
    2. Blink (16 frames / 0.67s)
    3. LookAround (88 frames / 3.67s)
    4. TailWag (68 frames / 2.83s)
    5. Walk (30 frames / 1.25s — 4-beat lateral feline walk with grounded stance paws)
    6. Sit (40 frames / 1.67s — smooth sit-down pose with grounded paws & curled tail)
    """
    bpy.context.scene.render.fps = 24
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="POSE")
    pb = arm_obj.pose.bones
    for b in pb:
        b.rotation_mode = "XYZ"

    # Eyelid meshes are pre-tucked UP at rest (0.0 = wide open); +1.18 rad around local +X closes them cleanly!
    OPEN_LID_X = 0.0
    BLINK_DELTA_X = 1.18

    def clear_pose():
        for b in pb:
            b.location = (0.0, 0.0, 0.0)
            b.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
            b.scale = (1.0, 1.0, 1.0)
        for side in ("L", "R"):
            pb[f"Eyelid{side}"].rotation_euler.x = OPEN_LID_X

    def key_all(frame, bone_names):
        for name in bone_names:
            b = pb[name]
            b.keyframe_insert(data_path="location", frame=frame)
            b.keyframe_insert(data_path="rotation_euler", frame=frame)
            b.keyframe_insert(data_path="scale", frame=frame)

    def finalize_action(name, start_f, end_f):
        act = arm_obj.animation_data.action
        act.name = name
        act.use_fake_user = True
        track = arm_obj.animation_data.nla_tracks.new()
        track.name = name
        strip = track.strips.new(name, start_f, act)
        strip.action_frame_start = start_f
        strip.action_frame_end = end_f
        strip.mute = True
        arm_obj.animation_data.action = None

    if not arm_obj.animation_data:
        arm_obj.animation_data_create()

    # --- 1. Idle_Breathe (0..96) ---
    arm_obj.animation_data.action = bpy.data.actions.new("Idle_Breathe")
    idle_bones = ["Spine", "Chest", "Neck", "Head", "EarL", "EarR", "EyelidL", "EyelidR", "Tail1", "Tail2", "Tail3"]
    for f in range(0, 97, 4):
        clear_pose()
        u = (f / 96.0) * 2.0 * math.pi
        pb["Chest"].scale = (1.0 + 0.014 * math.sin(u * 2), 1.0, 1.0 + 0.012 * math.sin(u * 2))
        pb["Spine"].rotation_euler.x = 0.012 * math.sin(u * 2)
        pb["Head"].rotation_euler.x = 0.025 * math.sin(u)
        pb["Head"].rotation_euler.z = 0.04 * math.sin(u)
        pb["EarL"].rotation_euler.z = 0.05 * math.sin(u * 2 + 0.4)
        pb["EarR"].rotation_euler.z = -0.05 * math.sin(u * 2 + 1.2)
        pb["Tail1"].rotation_euler.z = 0.14 * math.sin(u)
        pb["Tail2"].rotation_euler.z = 0.22 * math.sin(u - 0.5)
        pb["Tail3"].rotation_euler.z = 0.28 * math.sin(u - 1.0)
        # Natural blink around frame 52..60
        if 52 <= f <= 60:
            blink_u = math.sin(((f - 52) / 8.0) * math.pi)
            for s in ("L", "R"):
                pb[f"Eyelid{s}"].rotation_euler.x = OPEN_LID_X + BLINK_DELTA_X * blink_u
        key_all(f, idle_bones)
    finalize_action("Idle_Breathe", 0, 96)

    # --- 2. Blink (0..16) ---
    arm_obj.animation_data.action = bpy.data.actions.new("Blink")
    blink_bones = ["EyelidL", "EyelidR", "EarL", "EarR"]
    for f in range(0, 17, 2):
        clear_pose()
        u = math.sin((f / 16.0) * math.pi)
        for s in ("L", "R"):
            pb[f"Eyelid{s}"].rotation_euler.x = OPEN_LID_X + BLINK_DELTA_X * (u ** 1.3)
        pb["EarL"].rotation_euler.z = 0.04 * u
        pb["EarR"].rotation_euler.z = -0.04 * u
        key_all(f, blink_bones)
    finalize_action("Blink", 0, 16)

    # --- 3. LookAround (0..88) ---
    arm_obj.animation_data.action = bpy.data.actions.new("LookAround")
    look_bones = ["Neck", "Head", "EyeL", "EyeR", "EarL", "EarR", "EyelidL", "EyelidR", "Tail1", "Tail2"]
    for f in range(0, 89, 4):
        clear_pose()
        u = (f / 88.0) * 2.0 * math.pi
        yaw = 0.34 * math.sin(u)
        pb["Neck"].rotation_euler.z = yaw * 0.42
        pb["Head"].rotation_euler.z = yaw * 0.58
        pb["Head"].rotation_euler.y = 0.08 * math.sin(u)
        pb["Head"].rotation_euler.x = -0.05 * math.cos(u * 2)
        for s in ("L", "R"):
            pb[f"Eye{s}"].rotation_euler.z = yaw * 0.28
        pb["EarL"].rotation_euler.z = 0.10 * max(0.0, math.sin(u))
        pb["EarR"].rotation_euler.z = -0.10 * max(0.0, -math.sin(u))
        pb["Tail1"].rotation_euler.z = 0.12 * math.sin(u)
        pb["Tail2"].rotation_euler.z = 0.18 * math.sin(u - 0.6)
        key_all(f, look_bones)
    finalize_action("LookAround", 0, 88)

    # --- 4. TailWag (0..68) ---
    arm_obj.animation_data.action = bpy.data.actions.new("TailWag")
    tail_bones = ["Pelvis", "Tail1", "Tail2", "Tail3", "EyelidL", "EyelidR"]
    for f in range(0, 69, 4):
        clear_pose()
        u = (f / 68.0) * 2.0 * math.pi
        pb["Pelvis"].rotation_euler.z = 0.03 * math.sin(u)
        pb["Tail1"].rotation_euler.z = 0.32 * math.sin(u)
        pb["Tail1"].rotation_euler.x = 0.18 + 0.06 * math.cos(u)
        pb["Tail2"].rotation_euler.z = 0.44 * math.sin(u - 0.65)
        pb["Tail2"].rotation_euler.x = 0.10 * math.cos(u - 0.4)
        pb["Tail3"].rotation_euler.z = 0.52 * math.sin(u - 1.3)
        key_all(f, tail_bones)
    finalize_action("TailWag", 0, 68)

    # --- 5. Walk (0..30 — 4-beat lateral feline walk: HindL -> FrontL -> HindR -> FrontR) ---
    arm_obj.animation_data.action = bpy.data.actions.new("Walk")
    walk_bones = [
        "Pelvis", "Spine", "Chest", "Neck", "Head", "EyelidL", "EyelidR",
        "ScapulaL", "UpperArmL", "ForearmL", "PawL",
        "ScapulaR", "UpperArmR", "ForearmR", "PawR",
        "ThighL", "ShinL", "HindPawL",
        "ThighR", "ShinR", "HindPawR",
        "Tail1", "Tail2", "Tail3",
    ]
    # Phase offsets for lateral sequence walk
    phases = {"HindL": 0.0, "FrontL": -math.pi * 0.5, "HindR": -math.pi, "FrontR": -math.pi * 1.5}
    for f in range(0, 31, 2):
        clear_pose()
        a = (f / 30.0) * 2.0 * math.pi
        # Subtle vertical walk bob upward (Pelvis local +Z points world -Z, so negative Z lifts slightly above floor!)
        pb["Pelvis"].location.z = -0.005 * abs(math.sin(a))
        pb["Pelvis"].rotation_euler.y = 0.035 * math.sin(a)
        pb["Spine"].rotation_euler.z = 0.04 * math.sin(a)
        pb["Chest"].rotation_euler.y = -0.03 * math.sin(a)
        pb["Neck"].rotation_euler.x = -0.03 * math.cos(a)
        pb["Head"].rotation_euler.x = 0.035 * math.cos(a)  # head stabilization

        for side in ("L", "R"):
            fp = a + phases[f"Front{side}"]
            f_swing = max(0.0, -math.cos(fp))
            pb[f"Scapula{side}"].rotation_euler.x = 0.08 * math.sin(fp)
            pb[f"UpperArm{side}"].rotation_euler.x = 0.30 * math.sin(fp)
            pb[f"Forearm{side}"].rotation_euler.x = -0.52 * (f_swing ** 0.85)
            pb[f"Paw{side}"].rotation_euler.x = 0.24 * f_swing

            hp = a + phases[f"Hind{side}"]
            h_swing = max(0.0, -math.cos(hp))
            pb[f"Thigh{side}"].rotation_euler.x = 0.32 * math.sin(hp)
            pb[f"Shin{side}"].rotation_euler.x = 0.48 * (h_swing ** 0.85)
            pb[f"HindPaw{side}"].rotation_euler.x = -0.22 * h_swing

        pb["Tail1"].rotation_euler.x = 0.14
        pb["Tail1"].rotation_euler.z = 0.16 * math.sin(a)
        pb["Tail2"].rotation_euler.z = 0.22 * math.sin(a - 0.6)
        pb["Tail3"].rotation_euler.z = 0.25 * math.sin(a - 1.2)
        key_all(f, walk_bones)
    finalize_action("Walk", 0, 30)

    # --- 6. Sit (0..40 — smooth sit-down lowering rump while keeping front chest upright & all 4 paws grounded!) ---
    arm_obj.animation_data.action = bpy.data.actions.new("Sit")
    for f in range(0, 41, 4):
        clear_pose()
        t = min(1.0, f / 24.0)
        s = t * t * (3.0 - 2.0 * t)
        # Pelvis local +Z points world -Z: small positive location.z lowers rump to floor while front paws stay flush at Z=0
        pb["Pelvis"].location.z = 0.026 * s
        pb["Pelvis"].location.y = 0.008 * s
        pb["Pelvis"].rotation_euler.x = -0.46 * s
        pb["Spine"].rotation_euler.x = 0.16 * s
        pb["Chest"].rotation_euler.x = 0.26 * s
        pb["Neck"].rotation_euler.x = 0.08 * s
        pb["Head"].rotation_euler.x = -0.04 * s

        for side in ("L", "R"):
            pb[f"Scapula{side}"].rotation_euler.x = 0.10 * s
            pb[f"UpperArm{side}"].rotation_euler.x = -0.06 * s
            pb[f"Forearm{side}"].rotation_euler.x = 0.03 * s
            # Fold hind thighs forward & tuck shins neatly beside haunches on floor
            pb[f"Thigh{side}"].rotation_euler.x = 0.84 * s
            pb[f"Shin{side}"].rotation_euler.x = -0.74 * s
            pb[f"HindPaw{side}"].rotation_euler.x = 0.22 * s

        pb["Tail1"].rotation_euler.x = 0.22 * s
        pb["Tail1"].rotation_euler.z = 0.58 * s
        pb["Tail2"].rotation_euler.z = 0.65 * s
        pb["Tail3"].rotation_euler.z = 0.48 * s + 0.06 * math.sin((f / 40.0) * math.pi * 2) * s
        key_all(f, walk_bones)
    finalize_action("Sit", 0, 40)

    clear_pose()
    bpy.ops.object.mode_set(mode="OBJECT")


def render_previews(out_dir, arm_obj):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 768
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 92
    scene.view_settings.view_transform = "AgX"

    world = bpy.data.worlds.new("TracePreviewWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.78, 0.80, 0.82, 1.0)
    bg.inputs["Strength"].default_value = 0.85

    def add_light(name, loc, rot, color, energy, size=1.0):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.color, ld.energy, ld.size = color, energy, size
        lo = bpy.data.objects.new(name, ld)
        lo.location, lo.rotation_euler = loc, rot
        bpy.context.collection.objects.link(lo)

    add_light("Key", (0.8, -1.0, 0.9), (0.95, 0.0, 0.65), (1.0, 0.96, 0.92), 28, 0.9)
    add_light("Fill", (-0.9, -0.8, 0.6), (1.1, 0.0, -0.7), (0.86, 0.92, 1.0), 14, 1.2)
    add_light("Rim", (0.0, 1.1, 0.8), (1.0, 0.0, 3.14), (0.92, 0.95, 1.0), 18, 1.0)

    bpy.ops.mesh.primitive_plane_add(size=2.5, location=(0, 0, -0.0005))
    fl = bpy.context.active_object
    fm = bpy.data.materials.new("StudioFloor")
    fm.use_nodes = True
    fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.82, 0.80, 0.77, 1.0)
    fm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.55
    fl.data.materials.append(fm)

    cam_d = bpy.data.cameras.new("Cam")
    cam = bpy.data.objects.new("Cam", cam_d)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    def shoot(name, loc, target, lens=68):
        cam.location = Vector(loc)
        cam_d.lens = lens
        cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(out_dir, name)
        bpy.ops.render.render(write_still=True)

    # Standing front/3-4 & side views (framed cleanly head-to-paws-to-tail)
    arm_obj.animation_data.action = bpy.data.actions["Idle_Breathe"]
    scene.frame_set(0)
    shoot("ns11_standing_34.jpg", (0.62, -0.78, 0.30), (0.0, 0.0, 0.17), lens=60)
    shoot("ns11_side.jpg", (0.92, 0.0, 0.22), (0.0, 0.02, 0.17), lens=60)
    # Sit pose & Walk mid-stride previews
    arm_obj.animation_data.action = bpy.data.actions["Sit"]
    scene.frame_set(32)
    shoot("ns11_sit.jpg", (0.62, -0.76, 0.30), (0.0, 0.0, 0.16), lens=60)
    arm_obj.animation_data.action = bpy.data.actions["Walk"]
    scene.frame_set(8)
    shoot("ns11_walk.jpg", (0.88, -0.25, 0.22), (0.0, 0.01, 0.17), lens=60)
    arm_obj.animation_data.action = None


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=SRC_GLB)
    body = [o for o in bpy.data.objects if o.type == "MESH"][0]
    body.name = "NS11CatBody"

    print("Rasterizing 3D coordinates to 2048x2048 UV space...")
    pos_map, nrm_map = rasterize_3d_attrs_to_uv(body.data, res=2048)
    print("Synthesizing 2K NS11 silver-shaded coat (no tabby bars) + 1K fur normal/ORM + emerald iris...")
    albedo, norm_1k, orm_1k = build_ns11_textures(pos_map, nrm_map, res=2048)

    albedo_img = np_to_blender_image("NS11Albedo2K", albedo, colorspace="sRGB", fmt="JPEG")
    normal_img = np_to_blender_image("NS11Normal1K", norm_1k, colorspace="Non-Color", fmt="PNG")
    orm_img = np_to_blender_image("NS11ORM1K", orm_1k, colorspace="Non-Color", fmt="JPEG")
    iris_img = np_to_blender_image("NS11EmeraldIris512", build_emerald_iris_texture(512), colorspace="sRGB", fmt="JPEG")

    print("Sculpting standing NS11 British Shorthair proportions in real metre scale...")
    scale, min_z = sculpt_standing_ns11(body)

    mat = bpy.data.materials.new("NS11SilverCoat")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    n_alb = nt.nodes.new("ShaderNodeTexImage"); n_alb.image = albedo_img
    nt.links.new(n_alb.outputs["Color"], bsdf.inputs["Base Color"])
    n_orm = nt.nodes.new("ShaderNodeTexImage"); n_orm.image = orm_img
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(n_orm.outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
    bsdf.inputs["Metallic"].default_value = 0.0
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.70
        bsdf.inputs["Sheen Roughness"].default_value = 0.54
    n_nrm = nt.nodes.new("ShaderNodeTexImage"); n_nrm.image = normal_img
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.90
    nt.links.new(n_nrm.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])

    body.data.materials.clear()
    body.data.materials.append(mat)
    for p in body.data.polygons:
        p.use_smooth = True

    print("Building emerald eyes, eyelids, whiskers & 29-bone quadruped rig...")
    parts = build_eyes_and_whiskers(iris_img, scale, min_z)
    arm_obj = build_quadruped_armature(scale, min_z)
    skin_cat_to_armature(body, parts, arm_obj)

    print("Baking 6 animations (Idle_Breathe, Blink, LookAround, TailWag, Walk, Sit)...")
    create_animations(arm_obj)

    export_objs = [arm_obj, body, *parts.values()]
    bpy.ops.object.select_all(action="DESELECT")
    for o in export_objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj

    print("Exporting", OUT_GLB)
    bpy.ops.export_scene.gltf(
        filepath=OUT_GLB,
        export_format="GLB",
        use_selection=True,
        export_animations=True,
        export_nla_strips=True,
        export_image_format="AUTO",
        export_jpeg_quality=86,
        export_materials="EXPORT",
        export_skins=True,
        export_def_bones=False,
    )
    print("Exported:", OUT_GLB, os.path.getsize(OUT_GLB), "bytes, bones:", len(arm_obj.data.bones))

    if preview_dir:
        print("Rendering Blender QA previews to", preview_dir)
        render_previews(preview_dir, arm_obj)


if __name__ == "__main__":
    main()
