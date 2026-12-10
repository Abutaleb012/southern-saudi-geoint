"""Header background for the GEOINT page: the border region at night.
Settlement lights from WorldPop 2026 residents per km2, country and region outlines,
the Saudi-Yemen border, and confirmed incident sites as red glows. Dark and light versions."""
import json
import numpy as np, cv2, rasterio
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_bounds

import sys
AR = 'ar' in sys.argv[1:]          # Arabic page: text sits on the right, so put the region on the left
W0, E0, S0, N0 = (40.6, 50.8, 14.5, 22.65) if AR else (36.0, 46.2, 14.5, 22.65)   # tall frame so it covers the whole header
PX = 230                                   # px per degree of longitude
W = int((E0 - W0) * PX)
H = int((N0 - S0) * PX / np.cos(np.radians(18.2)))
tr = from_bounds(W0, S0, E0, N0, W, H)

with rasterio.open('data/residents_per_km2_2026_330m.tif') as src:
    dens = np.zeros((H, W), np.float32)
    reproject(rasterio.band(src, 1), dens, dst_transform=tr, dst_crs='EPSG:4326',
              resampling=Resampling.average, src_nodata=src.nodata, dst_nodata=0)
dens[~np.isfinite(dens)] = 0
v = np.clip(np.log1p(np.maximum(dens, 0)) / np.log1p(2500), 0, 1).astype(np.float32)

def xy(lon, lat):
    return (lon - W0) / (E0 - W0) * W, (N0 - lat) / (N0 - S0) * H

def rings(geom):
    t = geom['type']; c = geom['coordinates']
    polys = [c] if t == 'Polygon' else c if t == 'MultiPolygon' else []
    lines = [c] if t == 'LineString' else c if t == 'MultiLineString' else []
    for p in polys:
        for r in p:
            yield r
    for l in lines:
        yield l

def draw(img, gj, color, thick, alpha):
    m = np.zeros(img.shape[:2], np.uint8)
    for f in gj['features']:
        for r in rings(f['geometry']):
            pts = np.array([xy(x, y) for x, y in r], np.float32)
            cv2.polylines(m, [np.round(pts * 16).astype(np.int32)], False, 255, thick, cv2.LINE_AA, shift=4)
    a = (m.astype(np.float32) / 255 * alpha)[..., None]
    return (img.astype(np.float32) * (1 - a) + np.array(color, np.float32) * a).astype(np.uint8)

ctx = json.load(open('/home/claude/ctx/ctx_raw.geojson'))
regs = json.load(open('/home/claude/build/regions.geojson'))
border = json.load(open('data/border_line.geojson'))
D = json.load(open('/home/claude/geoint/data.json'))
sites = set()
for e in D['inc']:
    for la, lo, *_ in (e['mp'] or ([[e['lat'], e['lon']]] if e['lat'] is not None else [])):
        sites.add((lo, la))

def glow(points, sigma_small, sigma_big, size):
    m = np.zeros((H, W), np.float32)
    for lo, la in points:
        x, y = xy(lo, la)
        cv2.circle(m, (int(x), int(y)), size, 1.0, -1, cv2.LINE_AA)
    return np.clip(cv2.GaussianBlur(m, (0, 0), sigma_small) * 1.6 + cv2.GaussianBlur(m, (0, 0), sigma_big) * 2.2, 0, 1)

hal = glow(sites, 4, 22, 7)
vv = v ** 1.7
core = cv2.GaussianBlur(vv, (0, 0), 0.8)
halo = cv2.GaussianBlur(vv, (0, 0), 7.0)

def compose(bg, light, light_gain, halo_gain, inc, lines, grid, out):
    img = np.empty((H, W, 3), np.float32); img[:] = bg
    l = np.clip(core * light_gain + halo * halo_gain, 0, 1)[..., None]
    img = img * (1 - l) + np.array(light, np.float32) * l
    gm = np.zeros((H, W), np.uint8)
    for lon in range(int(np.ceil(W0)), int(E0) + 1):
        x = int(xy(lon, 0)[0]); cv2.line(gm, (x, 0), (x, H), 255, 1, cv2.LINE_AA)
    for lat in range(15, 23):
        y = int(xy(0, lat)[1]); cv2.line(gm, (0, y), (W, y), 255, 1, cv2.LINE_AA)
    ga = (gm.astype(np.float32) / 255 * 0.5)[..., None]
    img = np.clip(img * (1 - ga) + np.array(grid, np.float32) * ga, 0, 255).astype(np.uint8)
    img = draw(img, ctx, lines[0], 2, lines[1])
    img = draw(img, regs, lines[2], 2, lines[3])
    img = draw(img, border, inc, 3, 0.8)
    a = hal[..., None]
    img = (img.astype(np.float32) * (1 - a) + np.array(inc, np.float32) * a).astype(np.uint8)
    cv2.imwrite(out, cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 82])

compose(bg=(17, 20, 23), light=(255, 196, 120), light_gain=1.05, halo_gain=0.75, inc=(255, 90, 50),
        lines=((120, 135, 150), 0.55, (200, 210, 220), 0.6), grid=(60, 72, 85), out='./hero_' + ('ar_' if AR else '') + 'dark.jpg')
compose(bg=(255, 255, 255), light=(38, 70, 110), light_gain=1.0, halo_gain=0.45, inc=(214, 70, 38),
        lines=((150, 145, 135), 0.8, (60, 66, 74), 0.7), grid=(222, 226, 230), out='./hero_' + ('ar_' if AR else '') + 'light.jpg')
print(W, H, len(sites))
