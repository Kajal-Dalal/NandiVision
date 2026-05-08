"""Debug: extract features from a real image to see what the classifier sees."""
from PIL import Image
import numpy as np, sys, io, json, urllib3

def rgb_to_hsv_array(arr):
    r, g, b = arr[:,:,0], arr[:,:,1], arr[:,:,2]
    cmax = np.maximum(np.maximum(r, g), b)
    cmin = np.minimum(np.minimum(r, g), b)
    delta = cmax - cmin
    v = cmax
    s = np.where(cmax > 1e-6, delta / cmax, 0.0)
    h = np.zeros_like(r)
    mr = (cmax == r) & (delta > 1e-6)
    mg = (cmax == g) & (delta > 1e-6)
    mb = (cmax == b) & (delta > 1e-6)
    h[mr] = (60 * ((g[mr] - b[mr]) / delta[mr])) % 360
    h[mg] = 60 * ((b[mg] - r[mg]) / delta[mg]) + 120
    h[mb] = 60 * ((r[mb] - g[mb]) / delta[mb]) + 240
    return h, s, v

path = sys.argv[1] if len(sys.argv) > 1 else None
if not path:
    print("Usage: python debug_image.py <image_path>")
    sys.exit(1)

img = Image.open(path).convert("RGB").resize((160, 160))
arr = np.array(img, dtype=np.float32) / 255.0
h, s, v = rgb_to_hsv_array(arr)

bg_mask = (v > 0.92) & (s < 0.12)
fg = ~bg_mask
if fg.sum() < 200:
    fg = np.ones_like(bg_mask)

fh = h[fg]; fs = s[fg]; fv = v[fg]

print(f"\n=== Image Features: {path} ===")
print(f"  mean_v  = {np.mean(fv):.4f}  (brightness)")
print(f"  mean_s  = {np.mean(fs):.4f}  (saturation)")
print(f"  mean_h  = {np.mean(fh):.1f}   (hue 0-360)")
print(f"  dark_frac   = {(fv < 0.32).mean():.3f}  (pixels < 0.32 brightness)")
print(f"  bright_frac = {(fv > 0.68).mean():.3f}  (pixels > 0.68 brightness)")
print(f"  warm_frac   = {((fh>=0)&(fh<=60)&(fs>0.15)).mean():.3f}  (warm hue pixels)")
print(f"  std_v   = {np.std(fv):.4f}")
print(f"  std_s   = {np.std(fs):.4f}")

# Also call the API
http = urllib3.PoolManager()
with open(path, "rb") as f:
    data = f.read()
r = http.request("POST", "http://localhost:8000/predict",
                 fields={"file": ("img.jpg", data, "image/jpeg")})
d = json.loads(r.data)
print(f"\n  API prediction: {d['breed']} ({d['confidence']}%)")
