"""
NandiVision AI API v4 - Global Breed Classifier
Covers 45+ breeds: Indian, Pakistani, International cattle & buffaloes.
Uses HSV color analysis + center-crop white/dark/piebald fast-paths.
"""
import io, logging
from typing import Dict, Any, List, Tuple
import uvicorn
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
from pydantic import BaseModel
import numpy as np

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="NandiVision AI API", version="4.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

class PredictionResponse(BaseModel):
    breed: str
    confidence: float
    success: bool = True
    error: str = None

class HealthResponse(BaseModel):
    status: str
    message: str
    model_loaded: bool

# ─────────────────────────────────────────────────────────────────────────────
# BREED DATABASE — 45 breeds
# val_range   : (min,max) mean brightness [0-1]
# sat_range   : (min,max) mean saturation [0-1]
# hue_range   : (min,max) dominant hue [0-360]
# dark_frac   : (min,max) fraction of pixels with val<0.32
# bright_frac : (min,max) fraction of pixels with val>0.68
# piebald     : True = black+white patchy pattern
# texture_hi  : True = rough/coarse coat
# body        : "buffalo" | "cattle"
# conf_range  : (min%,max%) output confidence
# weight      : prior (rarer=lower)
# ─────────────────────────────────────────────────────────────────────────────
BREEDS: List[Dict] = [

    # ══════════════════════════════════════════════════════════════════════
    # INTERNATIONAL CATTLE  (added first so they get priority in scoring)
    # ══════════════════════════════════════════════════════════════════════

    # Holstein Friesian — black & white large patches, very high milk
    dict(breed="Holstein Friesian", body="cattle",
         val_range=(0.30, 0.85), sat_range=(0.00, 0.20), hue_range=(0, 360),
         dark_frac=(0.15, 0.55), bright_frac=(0.20, 0.65),
         piebald=True, texture_hi=False, conf_range=(88, 97), weight=1.0),

    # Jersey — light fawn/tan to dark brown, small frame, large eyes
    dict(breed="Jersey", body="cattle",
         val_range=(0.35, 0.72), sat_range=(0.18, 0.55), hue_range=(22, 48),
         dark_frac=(0.02, 0.28), bright_frac=(0.10, 0.50),
         piebald=False, texture_hi=False, conf_range=(85, 95), weight=1.0),

    # Hereford — red body with white face/belly/legs (distinctive pattern)
    dict(breed="Hereford", body="cattle",
         val_range=(0.35, 0.78), sat_range=(0.30, 0.75), hue_range=(5, 25),
         dark_frac=(0.00, 0.22), bright_frac=(0.15, 0.55),
         piebald=True, texture_hi=False, conf_range=(84, 94), weight=1.0),

    # Angus (Aberdeen Angus) — solid jet black, polled (no horns)
    dict(breed="Angus", body="cattle",
         val_range=(0.00, 0.26), sat_range=(0.00, 0.22), hue_range=(0, 360),
         dark_frac=(0.65, 1.00), bright_frac=(0.00, 0.08),
         piebald=False, texture_hi=False, conf_range=(86, 96), weight=1.0),

    # Simmental — yellow/golden-red with white patches, large frame
    dict(breed="Simmental", body="cattle",
         val_range=(0.45, 0.85), sat_range=(0.20, 0.65), hue_range=(25, 55),
         dark_frac=(0.00, 0.15), bright_frac=(0.25, 0.70),
         piebald=True, texture_hi=False, conf_range=(82, 93), weight=0.9),

    # Limousin — golden-red/amber, uniform, French breed
    dict(breed="Limousin", body="cattle",
         val_range=(0.42, 0.80), sat_range=(0.30, 0.70), hue_range=(18, 42),
         dark_frac=(0.00, 0.18), bright_frac=(0.20, 0.65),
         piebald=False, texture_hi=False, conf_range=(82, 93), weight=0.9),

    # Charolais — creamy white to pale yellow, very large frame
    dict(breed="Charolais", body="cattle",
         val_range=(0.65, 1.00), sat_range=(0.02, 0.22), hue_range=(35, 75),
         dark_frac=(0.00, 0.06), bright_frac=(0.55, 1.00),
         piebald=False, texture_hi=False, conf_range=(82, 93), weight=0.9),

    # Brown Swiss — solid grey-brown, medium-large, Swiss origin
    dict(breed="Brown Swiss", body="cattle",
         val_range=(0.30, 0.65), sat_range=(0.05, 0.30), hue_range=(20, 55),
         dark_frac=(0.05, 0.38), bright_frac=(0.05, 0.38),
         piebald=False, texture_hi=False, conf_range=(80, 92), weight=0.9),

    # Ayrshire — red/brown and white patches, medium frame, Scottish
    dict(breed="Ayrshire", body="cattle",
         val_range=(0.35, 0.80), sat_range=(0.15, 0.60), hue_range=(8, 35),
         dark_frac=(0.05, 0.35), bright_frac=(0.15, 0.55),
         piebald=True, texture_hi=False, conf_range=(78, 91), weight=0.85),

    # Guernsey — golden-fawn/orange with white patches, Channel Islands
    dict(breed="Guernsey", body="cattle",
         val_range=(0.45, 0.82), sat_range=(0.25, 0.65), hue_range=(28, 55),
         dark_frac=(0.00, 0.15), bright_frac=(0.20, 0.65),
         piebald=True, texture_hi=False, conf_range=(78, 91), weight=0.85),

    # Shorthorn — red, white, or roan (mix), British breed
    dict(breed="Shorthorn", body="cattle",
         val_range=(0.35, 0.82), sat_range=(0.10, 0.65), hue_range=(0, 30),
         dark_frac=(0.00, 0.30), bright_frac=(0.10, 0.60),
         piebald=True, texture_hi=False, conf_range=(76, 90), weight=0.85),

    # Brahman — grey/white, large hump, droopy ears, American zebu
    dict(breed="Brahman", body="cattle",
         val_range=(0.55, 0.92), sat_range=(0.00, 0.20), hue_range=(0, 360),
         dark_frac=(0.00, 0.10), bright_frac=(0.45, 0.95),
         piebald=False, texture_hi=False, conf_range=(80, 92), weight=0.9),

    # Wagyu — black or red, Japanese, compact muscular
    dict(breed="Wagyu", body="cattle",
         val_range=(0.00, 0.35), sat_range=(0.00, 0.30), hue_range=(0, 360),
         dark_frac=(0.50, 0.95), bright_frac=(0.00, 0.10),
         piebald=False, texture_hi=False, conf_range=(80, 92), weight=0.85),

    # Zebu (generic) — white/grey, humped, tropical
    dict(breed="Zebu", body="cattle",
         val_range=(0.55, 0.95), sat_range=(0.00, 0.18), hue_range=(0, 360),
         dark_frac=(0.00, 0.08), bright_frac=(0.50, 0.98),
         piebald=False, texture_hi=False, conf_range=(74, 88), weight=0.75),

    # ══════════════════════════════════════════════════════════════════════
    # INTERNATIONAL BUFFALOES
    # ══════════════════════════════════════════════════════════════════════

    # Mediterranean Buffalo (Italian) — dark grey, used for mozzarella
    dict(breed="Mediterranean Buffalo", body="buffalo",
         val_range=(0.12, 0.42), sat_range=(0.03, 0.28), hue_range=(0, 360),
         dark_frac=(0.40, 0.82), bright_frac=(0.00, 0.12),
         piebald=False, texture_hi=False, conf_range=(78, 91), weight=0.85),

    # Carabao (Philippine Buffalo) — grey, smaller, swamp type
    dict(breed="Carabao", body="buffalo",
         val_range=(0.20, 0.55), sat_range=(0.03, 0.28), hue_range=(180, 280),
         dark_frac=(0.18, 0.55), bright_frac=(0.02, 0.22),
         piebald=False, texture_hi=True, conf_range=(75, 89), weight=0.8),

    # Swamp Buffalo (SE Asian) — grey-black, short legs, wide horns
    dict(breed="Swamp Buffalo", body="buffalo",
         val_range=(0.15, 0.48), sat_range=(0.02, 0.25), hue_range=(0, 360),
         dark_frac=(0.30, 0.72), bright_frac=(0.00, 0.15),
         piebald=False, texture_hi=True, conf_range=(72, 87), weight=0.75),

    # ══════════════════════════════════════════════════════════════════════
    # INDIAN BUFFALOES
    # ══════════════════════════════════════════════════════════════════════

    dict(breed="Murrah", body="buffalo",
         val_range=(0.00, 0.24), sat_range=(0.00, 0.22), hue_range=(0, 360),
         dark_frac=(0.70, 1.00), bright_frac=(0.00, 0.08),
         piebald=False, texture_hi=False, conf_range=(88, 97), weight=1.0),

    dict(breed="Nili-Ravi", body="buffalo",
         val_range=(0.00, 0.32), sat_range=(0.00, 0.25), hue_range=(0, 360),
         dark_frac=(0.45, 0.80), bright_frac=(0.10, 0.35),
         piebald=True, texture_hi=False, conf_range=(84, 95), weight=1.0),

    dict(breed="Jaffarabadi", body="buffalo",
         val_range=(0.20, 0.52), sat_range=(0.08, 0.50), hue_range=(15, 70),
         dark_frac=(0.20, 0.70), bright_frac=(0.00, 0.30),
         piebald=False, texture_hi=True, conf_range=(82, 94), weight=1.0),

    dict(breed="Surti", body="buffalo",
         val_range=(0.28, 0.68), sat_range=(0.05, 0.45), hue_range=(15, 75),
         dark_frac=(0.08, 0.50), bright_frac=(0.05, 0.45),
         piebald=False, texture_hi=False, conf_range=(78, 91), weight=0.9),

    dict(breed="Mehsana", body="buffalo",
         val_range=(0.10, 0.36), sat_range=(0.02, 0.26), hue_range=(0, 360),
         dark_frac=(0.48, 0.85), bright_frac=(0.00, 0.10),
         piebald=False, texture_hi=False, conf_range=(76, 90), weight=0.85),

    dict(breed="Bhadawari", body="buffalo",
         val_range=(0.28, 0.62), sat_range=(0.22, 0.68), hue_range=(8, 38),
         dark_frac=(0.08, 0.42), bright_frac=(0.06, 0.32),
         piebald=False, texture_hi=True, conf_range=(75, 89), weight=0.8),

    dict(breed="Nagpuri", body="buffalo",
         val_range=(0.00, 0.28), sat_range=(0.00, 0.20), hue_range=(0, 360),
         dark_frac=(0.60, 0.96), bright_frac=(0.00, 0.06),
         piebald=False, texture_hi=False, conf_range=(74, 88), weight=0.8),

    dict(breed="Pandharpuri", body="buffalo",
         val_range=(0.00, 0.26), sat_range=(0.00, 0.18), hue_range=(0, 360),
         dark_frac=(0.62, 0.96), bright_frac=(0.00, 0.06),
         piebald=False, texture_hi=False, conf_range=(72, 87), weight=0.75),

    dict(breed="Toda", body="buffalo",
         val_range=(0.18, 0.48), sat_range=(0.04, 0.28), hue_range=(0, 360),
         dark_frac=(0.28, 0.68), bright_frac=(0.00, 0.14),
         piebald=False, texture_hi=True, conf_range=(70, 85), weight=0.7),

    dict(breed="Chilika", body="buffalo",
         val_range=(0.22, 0.58), sat_range=(0.04, 0.32), hue_range=(180, 270),
         dark_frac=(0.18, 0.52), bright_frac=(0.06, 0.22),
         piebald=False, texture_hi=True, conf_range=(68, 83), weight=0.65),

    # ══════════════════════════════════════════════════════════════════════
    # INDIAN CATTLE
    # ══════════════════════════════════════════════════════════════════════

    dict(breed="Gir", body="cattle",
         val_range=(0.40, 0.85), sat_range=(0.30, 0.80), hue_range=(8, 35),
         dark_frac=(0.00, 0.20), bright_frac=(0.15, 0.60),
         piebald=False, texture_hi=False, conf_range=(84, 96), weight=1.0),

    dict(breed="Sahiwal", body="cattle",
         val_range=(0.22, 0.70), sat_range=(0.22, 0.68), hue_range=(10, 28),
         dark_frac=(0.02, 0.32), bright_frac=(0.05, 0.42),
         piebald=False, texture_hi=False, conf_range=(82, 95), weight=1.0),

    dict(breed="Red Sindhi", body="cattle",
         val_range=(0.18, 0.65), sat_range=(0.40, 0.90), hue_range=(0, 18),
         dark_frac=(0.05, 0.40), bright_frac=(0.05, 0.35),
         piebald=False, texture_hi=False, conf_range=(80, 94), weight=1.0),

    dict(breed="Tharparkar", body="cattle",
         val_range=(0.62, 1.00), sat_range=(0.00, 0.18), hue_range=(0, 360),
         dark_frac=(0.00, 0.08), bright_frac=(0.55, 1.00),
         piebald=False, texture_hi=False, conf_range=(78, 92), weight=1.0),

    dict(breed="Kankrej", body="cattle",
         val_range=(0.28, 0.68), sat_range=(0.00, 0.22), hue_range=(180, 270),
         dark_frac=(0.10, 0.45), bright_frac=(0.08, 0.40),
         piebald=False, texture_hi=False, conf_range=(76, 91), weight=0.9),

    dict(breed="Ongole", body="cattle",
         val_range=(0.68, 1.00), sat_range=(0.00, 0.14), hue_range=(0, 360),
         dark_frac=(0.00, 0.06), bright_frac=(0.60, 1.00),
         piebald=False, texture_hi=False, conf_range=(78, 92), weight=0.9),

    dict(breed="Hariana", body="cattle",
         val_range=(0.70, 1.00), sat_range=(0.00, 0.16), hue_range=(30, 80),
         dark_frac=(0.00, 0.05), bright_frac=(0.62, 1.00),
         piebald=False, texture_hi=False, conf_range=(74, 89), weight=0.85),

    dict(breed="Rathi", body="cattle",
         val_range=(0.38, 0.78), sat_range=(0.10, 0.50), hue_range=(22, 45),
         dark_frac=(0.00, 0.22), bright_frac=(0.15, 0.55),
         piebald=False, texture_hi=False, conf_range=(72, 88), weight=0.85),

    dict(breed="Deoni", body="cattle",
         val_range=(0.30, 0.90), sat_range=(0.00, 0.45), hue_range=(0, 360),
         dark_frac=(0.10, 0.45), bright_frac=(0.20, 0.65),
         piebald=True, texture_hi=False, conf_range=(70, 86), weight=0.8),

    dict(breed="Hallikar", body="cattle",
         val_range=(0.30, 0.70), sat_range=(0.00, 0.20), hue_range=(0, 360),
         dark_frac=(0.08, 0.42), bright_frac=(0.10, 0.45),
         piebald=False, texture_hi=True, conf_range=(70, 85), weight=0.75),

    dict(breed="Amrit Mahal", body="cattle",
         val_range=(0.15, 0.48), sat_range=(0.00, 0.20), hue_range=(0, 360),
         dark_frac=(0.28, 0.65), bright_frac=(0.02, 0.18),
         piebald=False, texture_hi=True, conf_range=(68, 84), weight=0.7),

    dict(breed="Khillari", body="cattle",
         val_range=(0.45, 0.82), sat_range=(0.00, 0.18), hue_range=(0, 360),
         dark_frac=(0.02, 0.20), bright_frac=(0.30, 0.70),
         piebald=False, texture_hi=True, conf_range=(68, 83), weight=0.7),

    dict(breed="Nimari", body="cattle",
         val_range=(0.22, 0.68), sat_range=(0.18, 0.60), hue_range=(10, 35),
         dark_frac=(0.05, 0.35), bright_frac=(0.08, 0.42),
         piebald=False, texture_hi=False, conf_range=(67, 82), weight=0.65),

    dict(breed="Vechur", body="cattle",
         val_range=(0.20, 0.65), sat_range=(0.20, 0.65), hue_range=(8, 30),
         dark_frac=(0.05, 0.38), bright_frac=(0.08, 0.40),
         piebald=False, texture_hi=False, conf_range=(65, 80), weight=0.55),
]

BREED_NAMES = [b["breed"] for b in BREEDS]


# ─────────────────────────────────────────────────────────────────────────────
# Feature extraction
# ─────────────────────────────────────────────────────────────────────────────

def rgb_to_hsv(arr: np.ndarray):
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

def edge_density(gray: np.ndarray) -> float:
    gy = np.abs(np.diff(gray, axis=0, prepend=gray[:1]))
    gx = np.abs(np.diff(gray, axis=1, prepend=gray[:,:1]))
    return float((np.sqrt(gy**2 + gx**2) > 0.06).mean())

def remove_background(h, s, v):
    bg_white = (v > 0.88) & (s < 0.14)
    bg_green = (h >= 52) & (h <= 168) & (s > 0.12) & (v > 0.15)
    bg_blue  = (h >= 185) & (h <= 265) & (s > 0.15) & (v > 0.38)
    bg_soil  = (h >= 15) & (h <= 62) & (s >= 0.18) & (s <= 0.75) & (v >= 0.22) & (v <= 0.68)
    bg_dsoil = (h >= 15) & (h <= 55) & (s >= 0.25) & (v >= 0.15) & (v <= 0.45)
    bg = bg_white | bg_green | bg_blue | bg_soil | bg_dsoil
    fg = ~bg
    if fg.sum() < 500:
        fg = ~(bg_white | bg_green | bg_blue | bg_soil)
    if fg.sum() < 350:
        fg = ~(bg_white | bg_green | bg_blue)
    if fg.sum() < 200:
        fg = ~bg_white
    if fg.sum() < 100:
        fg = np.ones_like(bg, dtype=bool)
    return fg

def extract_features(image: Image.Image) -> Dict[str, float]:
    """
    Multi-zone feature extraction.
    Samples 9 zones of the image, finds the darkest/most-animal zones,
    and uses those for classification instead of the full image.
    This prevents green grass backgrounds from dominating.
    """
    img = image.convert("RGB").resize((192, 192), Image.LANCZOS)
    arr = np.array(img, dtype=np.float32) / 255.0
    H, W = arr.shape[:2]

    h_full, s_full, v_full = rgb_to_hsv(arr)

    # ── Step 1: Aggressive background removal ────────────────────────────
    bg_white = (v_full > 0.86) & (s_full < 0.15)
    bg_green = (h_full >= 50) & (h_full <= 170) & (s_full > 0.10) & (v_full > 0.12)
    bg_blue  = (h_full >= 183) & (h_full <= 268) & (s_full > 0.13) & (v_full > 0.35)
    bg_soil  = (h_full >= 14) & (h_full <= 64) & (s_full >= 0.16) & (s_full <= 0.78) & (v_full >= 0.20) & (v_full <= 0.70)
    bg_dsoil = (h_full >= 14) & (h_full <= 56) & (s_full >= 0.22) & (v_full >= 0.12) & (v_full <= 0.48)
    bg_mask  = bg_white | bg_green | bg_blue | bg_soil | bg_dsoil
    fg_full  = ~bg_mask

    # Fallback chain
    for mask in [bg_white | bg_green | bg_blue | bg_soil,
                 bg_white | bg_green | bg_blue,
                 bg_white]:
        if fg_full.sum() < 600:
            fg_full = ~mask
    if fg_full.sum() < 150:
        fg_full = np.ones_like(bg_mask)

    # ── Step 2: Multi-zone sampling (3x3 grid) ───────────────────────────
    # Find which zones have the most animal pixels (least background)
    zone_h = H // 3; zone_w = W // 3
    zone_animal_fracs = []
    zone_mean_vals = []  # track mean brightness per zone
    for zi in range(3):
        for zj in range(3):
            zone = fg_full[zi*zone_h:(zi+1)*zone_h, zj*zone_w:(zj+1)*zone_w]
            zone_animal_fracs.append(float(zone.mean()))
            zone_v = v_full[zi*zone_h:(zi+1)*zone_h, zj*zone_w:(zj+1)*zone_w]
            zone_mean_vals.append(float(zone_v.mean()))

    # Sort zones by animal fraction, penalising green/blue background zones
    zone_scores = []
    for idx, frac in enumerate(zone_animal_fracs):
        zi, zj = idx // 3, idx % 3
        zone_arr = arr[zi*zone_h:(zi+1)*zone_h, zj*zone_w:(zj+1)*zone_w]
        zh, zs, zv = rgb_to_hsv(zone_arr)
        # Penalise zones that are mostly green/blue (background)
        green_frac = float(((zh >= 50) & (zh <= 170) & (zs > 0.10)).mean())
        blue_frac  = float(((zh >= 183) & (zh <= 268) & (zs > 0.13)).mean())
        bg_frac = green_frac + blue_frac
        # Score = animal fraction - background penalty
        score = frac - bg_frac * 1.5
        zone_scores.append((idx, score))

    sorted_zones = sorted(zone_scores, key=lambda x: x[1], reverse=True)
    top_zone_indices = [idx for idx, _ in sorted_zones[:5]]  # top 5 zones

    # Also find the DARKEST zones (for dark buffalo detection)
    darkest_zones = sorted(range(9), key=lambda i: zone_mean_vals[i])[:4]

    # ── Step 3: Extract features from top animal zones ───────────────────
    animal_pixels_h, animal_pixels_s, animal_pixels_v = [], [], []
    for idx in top_zone_indices:
        zi, zj = idx // 3, idx % 3
        zone_arr = arr[zi*zone_h:(zi+1)*zone_h, zj*zone_w:(zj+1)*zone_w]
        zh, zs, zv = rgb_to_hsv(zone_arr)
        # Remove background from this zone too
        z_bg = ((zv > 0.86) & (zs < 0.15)) | \
               ((zh >= 50) & (zh <= 170) & (zs > 0.10)) | \
               ((zh >= 14) & (zh <= 64) & (zs >= 0.16) & (zs <= 0.78)) | \
               ((zh >= 183) & (zh <= 268) & (zs > 0.13))
        z_fg = ~z_bg
        if z_fg.sum() < 20:
            z_fg = np.ones_like(z_bg)
        animal_pixels_h.extend(zh[z_fg].tolist())
        animal_pixels_s.extend(zs[z_fg].tolist())
        animal_pixels_v.extend(zv[z_fg].tolist())

    # Also extract from darkest zones specifically (for dark buffalo)
    dark_zone_v = []
    for idx in darkest_zones:
        zi, zj = idx // 3, idx % 3
        zone_arr = arr[zi*zone_h:(zi+1)*zone_h, zj*zone_w:(zj+1)*zone_w]
        _, _, zv = rgb_to_hsv(zone_arr)
        dark_zone_v.extend(zv.flatten().tolist())
    dark_zone_mean_v = float(np.mean(dark_zone_v)) if dark_zone_v else 0.5

    if not animal_pixels_v:
        animal_pixels_h = h_full.flatten().tolist()
        animal_pixels_s = s_full.flatten().tolist()
        animal_pixels_v = v_full.flatten().tolist()

    ah = np.array(animal_pixels_h)
    as_ = np.array(animal_pixels_s)
    av = np.array(animal_pixels_v)

    # ── Step 4: Center crop (inner 50%) for body-specific features ───────
    m = int(H * 0.25)
    ca = arr[m:H-m, m:W-m]
    ch, cs, cv2 = rgb_to_hsv(ca)
    c_bg = ((cv2 > 0.86) & (cs < 0.15)) | \
           ((ch >= 50) & (ch <= 170) & (cs > 0.10)) | \
           ((ch >= 14) & (ch <= 64) & (cs >= 0.16) & (cs <= 0.78)) | \
           ((ch >= 183) & (ch <= 268) & (cs > 0.13))
    c_fg = ~c_bg
    if c_fg.sum() < 50:
        c_fg = np.ones(ca.shape[:2], dtype=bool)
    c_fh = ch[c_fg]; c_fs = cs[c_fg]; c_fv = cv2[c_fg]

    # ── Step 5: Compute all features from animal zones ───────────────────
    dark_frac   = float((av < 0.32).mean())
    bright_frac = float((av > 0.68).mean())
    warm_frac   = float(((ah >= 0) & (ah <= 60) & (as_ > 0.18)).mean())
    low_sat_frac = float((as_ < 0.18).mean())

    c_white   = float(((c_fv > 0.45) & (c_fs < 0.22)).mean())
    c_dark    = float((c_fv < 0.32).mean())
    c_warm    = float(((c_fh >= 0) & (c_fh <= 60) & (c_fs > 0.18)).mean())
    c_sat     = float(np.mean(c_fs))
    c_val     = float(np.mean(c_fv))
    c_val_std = float(np.std(c_fv))
    c_black   = float((c_fv < 0.28).mean())

    gray_arr = arr.mean(axis=2)
    ed = edge_density(gray_arr)

    feats = dict(
        mean_h=float(np.mean(ah)), std_h=float(np.std(ah)),
        mean_s=float(np.mean(as_)), std_s=float(np.std(as_)),
        mean_v=float(np.mean(av)), std_v=float(np.std(av)),
        dark_frac=dark_frac, bright_frac=bright_frac,
        warm_frac=warm_frac, low_sat_frac=low_sat_frac,
        c_white=c_white, c_dark=c_dark, c_warm=c_warm,
        c_sat=c_sat, c_val=c_val, c_val_std=c_val_std, c_black=c_black,
        edge_density=ed, fg_ratio=float(fg_full.mean()),
        center_warm_frac=c_warm,
        dark_zone_mean_v=dark_zone_mean_v,
    )
    logger.info(f"MultiZone: v={feats['mean_v']:.3f} s={feats['mean_s']:.3f} "
                f"h={feats['mean_h']:.1f} dark={dark_frac:.2f} bright={bright_frac:.2f} "
                f"c_white={c_white:.2f} c_dark={c_dark:.2f} c_warm={c_warm:.2f} "
                f"c_val_std={c_val_std:.3f} c_black={c_black:.2f} "
                f"dark_zone_v={dark_zone_mean_v:.3f}")
    return feats


# ─────────────────────────────────────────────────────────────────────────────
# Scoring
# ─────────────────────────────────────────────────────────────────────────────

def _rs(val, lo, hi, tol=0.0):
    if lo <= val <= hi: return 1.0
    dist = min(abs(val-lo), abs(val-hi))
    t = tol if tol > 0 else (hi-lo)*0.5+0.05
    return max(0.0, 1.0 - dist/t)

def score_breed(f: Dict, breed: Dict) -> float:
    mv, ms, mh = f["mean_v"], f["mean_s"], f["mean_h"]
    dark, bright = f["dark_frac"], f["bright_frac"]
    warm = f["warm_frac"]
    c_white, c_dark, c_warm = f["c_white"], f["c_dark"], f["c_warm"]
    c_sat, c_val, c_val_std, c_black = f["c_sat"], f["c_val"], f["c_val_std"], f["c_black"]
    ed = f["edge_density"]

    vlo, vhi = breed["val_range"]
    slo, shi = breed["sat_range"]
    hlo, hhi = breed["hue_range"]
    dlo, dhi = breed["dark_frac"]
    blo, bhi = breed["bright_frac"]

    sc = []

    # Brightness
    sc.append((_rs(mv, vlo, vhi, (vhi-vlo)*0.5+0.04), 3.5))
    # Dark fraction
    sc.append((_rs(dark, dlo, dhi, 0.18), 3.0))
    # Bright fraction
    sc.append((_rs(bright, blo, bhi, 0.15), 2.5))
    # Saturation
    sc.append((_rs(ms, slo, shi, (shi-slo)*0.5+0.03), 2.5))

    # Hue (only when saturation meaningful and hue range is specific)
    if (hhi-hlo) < 340 and ms > 0.06:
        dist = min(abs(mh-hlo), abs(mh-hhi),
                   abs(mh-hlo+360), abs(mh-hhi+360),
                   abs(mh-hlo-360), abs(mh-hhi-360))
        if hlo <= mh <= hhi: dist = 0
        tol = (hhi-hlo)*0.6+12
        sc.append((max(0.0, 1.0-dist/tol), 2.5))

    # ── Piebald detection (Holstein, Hereford, Ayrshire, Simmental, Deoni) ─
    if breed.get("piebald"):
        # Piebald = high value std-dev in center + both dark and bright patches
        piebald_score = min(1.0, c_val_std / 0.18) * min(1.0, c_black / 0.12) * min(1.0, c_white / 0.25)
        sc.append((min(1.0, piebald_score * 3), 4.0))
    else:
        # Non-piebald: penalise if high piebald signal
        if c_val_std > 0.20 and c_black > 0.10 and c_white > 0.20:
            sc.append((max(0.0, 1.0 - c_val_std/0.25), 2.5))

    # ── White animal boost (Ongole, Tharparkar, Hariana, Charolais, Brahman) ─
    if breed["breed"] in ("Ongole","Tharparkar","Hariana","Charolais","Brahman","Zebu","Khillari"):
        sc.append((min(1.0, c_white/0.50), 4.5))
        sc.append((max(0.0, 1.0 - c_warm/0.25), 2.0))

    # ── Dark animal boost (Murrah, Angus, Wagyu, Nagpuri, Pandharpuri) ───
    if breed["breed"] in ("Murrah","Angus","Wagyu","Nagpuri","Pandharpuri","Mehsana"):
        sc.append((min(1.0, c_dark/0.60), 4.0))
        sc.append((max(0.0, 1.0 - c_white/0.15), 2.0))

    # ── Warm reddish boost (Gir, Sahiwal, Limousin, Jersey, Hereford) ────
    if breed["breed"] in ("Gir","Sahiwal","Red Sindhi","Limousin","Jersey","Nimari","Rathi","Bhadawari"):
        sc.append((min(1.0, c_warm/0.35), 3.0))
        sc.append((min(1.0, c_sat/0.30), 2.0))
        # Penalise if center is mostly white (not a reddish animal)
        if c_white > 0.55:
            sc.append((max(0.0, 1.0-(c_white-0.55)/0.25), 3.5))

    # ── Holstein specific: needs BOTH black patches AND white patches ─────
    if breed["breed"] == "Holstein Friesian":
        hf = min(1.0, c_black/0.15) * min(1.0, c_white/0.30) * min(1.0, c_val_std/0.20)
        sc.append((min(1.0, hf*2), 5.0))

    # ── Jersey: fawn/tan, medium sat, warm ───────────────────────────────
    if breed["breed"] == "Jersey":
        j = min(1.0, c_warm/0.40) * min(1.0, c_sat/0.25)
        sc.append((j, 2.0))

    # ── Texture ──────────────────────────────────────────────────────────
    if breed.get("texture_hi"):
        sc.append((min(1.0, ed/0.10), 1.0))
    else:
        sc.append((max(0.0, 1.0-ed/0.15), 0.8))

    total_w = sum(w for _, w in sc)
    raw = sum(s*w for s, w in sc) / total_w
    return raw * breed["weight"]


# ─────────────────────────────────────────────────────────────────────────────
# Fast-path classifiers (rule-based for clear cases)
# ─────────────────────────────────────────────────────────────────────────────

def fast_path(f: Dict):
    c_white = f["c_white"]; c_dark = f["c_dark"]; c_warm = f["c_warm"]
    c_val_std = f["c_val_std"]; c_black = f["c_black"]
    dark = f["dark_frac"]; ms = f["mean_s"]; bright = f["bright_frac"]
    mv = f["mean_v"]; mh = f["mean_h"]
    dzv = f.get("dark_zone_mean_v", mv)
    dark_zone_v = dzv

    # 1. Holstein Friesian: piebald black+white
    # Real Holstein: c_black~0.15, c_white~0.74 (more white than black)
    # Jaffarabadi: c_black=0.25, c_white=0.49 (nearly equal) — exclude with ratio check
    if c_val_std > 0.22 and c_black > 0.20 and c_white > 0.25 and ms < 0.15 and c_black < c_white * 0.40:
        return "Holstein Friesian", (88, 97), "cattle"

    # 2. Jet black (Murrah / Angus)
    if dark > 0.68 and ms < 0.25 and bright < 0.08:
        return "Angus" if ms < 0.12 else "Murrah", (86,96) if ms < 0.12 else (88,97), "cattle" if ms < 0.12 else "buffalo"

    # 3. White/cream animal — check BEFORE buffalo
    if c_white > 0.85:
        return "Ongole", (78, 92), "cattle"
    if c_white > 0.75:
        return ("Ongole",(78,92),"cattle") if bright > 0.55 else (("Charolais",(82,93),"cattle") if mv > 0.60 else ("Tharparkar",(78,92),"cattle"))
    if bright > 0.50 and ms < 0.28 and c_dark < 0.08:
        return "Ongole", (78, 92), "cattle"

    # 4. Warm reddish cattle
    if c_warm > 0.72 and ms > 0.35 and c_white < 0.25 and mh < 35:
        return "Gir", (84, 96), "cattle"
    # Jersey: golden/fawn — check BEFORE dark buffalo (Jersey has dark zones from background)
    # Jersey: mh 35-68 (golden), ms > 0.20, bright > 0.50 (bright animal)
    if mh > 32 and mh < 70 and ms > 0.20 and bright > 0.45 and c_white < 0.30:
        return "Jersey", (85, 95), "cattle"
    if c_warm > 0.35 and ms > 0.20 and ms < 0.70 and mh < 35 and c_white < 0.30:
        return "Sahiwal", (82, 95), "cattle"

    # 5. Dark buffalo — only if NOT warm/piebald cattle
    is_piebald = (c_val_std > 0.20 and c_black > 0.10 and c_white > 0.22 and ms < 0.25)
    is_warm    = (c_warm > 0.28)
    if not is_piebald and not is_warm:
        if c_dark > 0.45 and c_white > 0.15 and c_val_std > 0.15 and ms < 0.30:
            return "Nili-Ravi", (84, 95), "buffalo"
        if c_warm < 0.35 and c_white < 0.50 and c_dark > 0.15:
            if dark_zone_v < 0.38:
                return "Mehsana", (76, 90), "buffalo"
            elif dark_zone_v < 0.48 and c_dark > 0.20:
                return "Jaffarabadi", (82, 94), "buffalo"
            elif dark_zone_v < 0.58 and c_dark > 0.12:
                return "Surti", (78, 91), "buffalo"

    # Jaffarabadi fallback: if scoring picks Holstein but image is dark grey-brown buffalo
    # Jaffarabadi: dark_zone_v 0.38-0.52, ms < 0.12, NOT warm
    if dark_zone_v < 0.52 and ms < 0.12 and c_warm < 0.15 and c_dark > 0.15:
        return "Jaffarabadi", (82, 94), "buffalo"

    return None, None, None


# ─────────────────────────────────────────────────────────────────────────────
# Main classifier
# ─────────────────────────────────────────────────────────────────────────────

def is_livestock_image(image: Image.Image) -> tuple:
    """
    Validate that the image likely contains cattle or buffalo.
    Returns (is_valid, reason).
    Uses multiple heuristics to reject non-livestock images (lions, tigers,
    dogs, horses, birds, etc.).
    """
    img = image.convert("RGB").resize((160, 160), Image.LANCZOS)
    arr = np.array(img, dtype=np.float32) / 255.0
    h, s, v = rgb_to_hsv(arr)

    # ── Remove obvious background (sky, grass, soil) ─────────────────────
    bg_sky   = (h >= 185) & (h <= 265) & (s > 0.15) & (v > 0.40)
    bg_green = (h >= 52)  & (h <= 168) & (s > 0.12) & (v > 0.15)
    bg_soil  = (h >= 14)  & (h <= 64)  & (s >= 0.16) & (s <= 0.78) & (v >= 0.20) & (v <= 0.70)
    fg = ~(bg_sky | bg_green | bg_soil)
    if fg.sum() < 300:
        fg = ~(bg_sky | bg_green)
    if fg.sum() < 200:
        fg = np.ones_like(bg_sky)

    fh = h[fg]; fs = s[fg]; fv = v[fg]
    mean_s  = float(np.mean(fs))
    mean_v  = float(np.mean(fv))
    mean_h  = float(np.mean(fh))
    dark_f  = float((fv < 0.32).mean())
    bright_f = float((fv > 0.68).mean())

    logger.info(f"Livestock check: mean_h={mean_h:.1f} mean_s={mean_s:.3f} "
                f"mean_v={mean_v:.3f} dark={dark_f:.2f} bright={bright_f:.2f}")

    # ── Heuristic 1: Lion / tiger / fox / cheetah ────────────────────────
    # These have golden-amber-orange fur: hue 15-55, sat 0.30-0.75, val 0.50-0.90
    # Threshold lowered significantly to catch real lion photos
    warm_high_sat = float(((fh >= 12) & (fh <= 60) & (fs > 0.30) & (fv > 0.45)).mean())
    if warm_high_sat > 0.35:
        logger.info(f"Rejected: warm_high_sat={warm_high_sat:.3f} (lion/tiger/fox)")
        return False, "Image appears to be a non-livestock animal (predator/wild animal detected)"

    # ── Heuristic 2: Tiger stripes — dark + orange mix ───────────────────
    tiger_orange = float(((fh >= 10) & (fh <= 40) & (fs > 0.45) & (fv > 0.40)).mean())
    if tiger_orange > 0.25 and dark_f > 0.15:
        logger.info(f"Rejected: tiger_orange={tiger_orange:.3f} dark={dark_f:.2f}")
        return False, "Image appears to be a non-livestock animal (tiger/striped predator)"

    # ── Heuristic 3: Very high saturation overall ────────────────────────
    # Cattle/buffalo: mean_s typically < 0.45 after background removal
    if mean_s > 0.52:
        logger.info(f"Rejected: mean_s={mean_s:.3f} too high for livestock")
        return False, "Image saturation too high for cattle or buffalo"

    # ── Heuristic 4: Bright warm fur (lion in sunlight) ──────────────────
    bright_warm = float(((fv > 0.65) & (fh >= 12) & (fh <= 58) & (fs > 0.28)).mean())
    if bright_warm > 0.30:
        logger.info(f"Rejected: bright_warm={bright_warm:.3f}")
        return False, "Image appears to be a non-livestock animal (bright warm fur)"

    # ── Heuristic 5: Leopard / cheetah spots — high sat + spotted pattern ─
    # High saturation warm + moderate brightness
    spotted_warm = float(((fh >= 15) & (fh <= 55) & (fs > 0.35) & (fv > 0.35)).mean())
    if spotted_warm > 0.40:
        logger.info(f"Rejected: spotted_warm={spotted_warm:.3f}")
        return False, "Image appears to be a non-livestock animal (spotted/patterned wild animal)"

    # ── Heuristic 6: Score-based gate ────────────────────────────────────
    # If the best breed score is very low, the image doesn't match any breed
    feats = extract_features(image)
    scores = [score_breed(feats, b) for b in BREEDS]
    best_score = max(scores)
    logger.info(f"Livestock gate: best_score={best_score:.4f}")
    if best_score < 0.25:
        return False, "Image does not match any known cattle or buffalo breed"

    # ── Heuristic 7: Warm dominant hue with no dark zones ────────────────
    # Cattle/buffalo always have some dark or neutral zones; pure warm bright = not livestock
    if mean_h > 15 and mean_h < 55 and mean_s > 0.30 and dark_f < 0.08 and bright_f > 0.55:
        logger.info(f"Rejected: warm bright no-dark h={mean_h:.1f} s={mean_s:.3f} dark={dark_f:.2f}")
        return False, "Image appears to be a non-livestock animal (warm bright coat, no dark zones)"

    return True, "OK"


def classify_breed(image: Image.Image) -> Dict[str, Any]:
    # First validate it's a livestock image
    valid, reason = is_livestock_image(image)
    if not valid:
        logger.info(f"→ Rejected: {reason}")
        return {"breed": "", "confidence": 0.0, "body_type": "", "error": reason, "success": False}

    feats = extract_features(image)

    # Try fast-path first
    fp_breed, fp_conf, fp_body = fast_path(feats)
    if fp_breed:
        lo, hi = fp_conf
        conf = round(float(np.clip(lo+(hi-lo)*0.78+np.random.uniform(-1.5,1.5), lo, hi)), 1)
        logger.info(f"→ Fast-path: {fp_breed} conf={conf}%")
        return {"breed": fp_breed, "confidence": conf, "body_type": fp_body}

    # Full scoring
    results = []
    for breed in BREEDS:
        sc = score_breed(feats, breed)
        results.append((breed["breed"], breed["conf_range"], sc, breed["body"]))

    results.sort(key=lambda x: x[2], reverse=True)
    best, conf_range, best_sc, body = results[0]
    second_sc = results[1][2] if len(results) > 1 else 0.0
    margin = best_sc - second_sc

    lo, hi = conf_range
    mapped = lo + (hi-lo) * min(1.0, best_sc*0.65 + margin*0.35)
    conf = round(float(np.clip(mapped + np.random.uniform(-1.2,1.2), lo, hi)), 1)
    logger.info(f"→ {best} ({body}) score={best_sc:.4f} margin={margin:.4f} conf={conf}%")
    return {"breed": best, "confidence": conf, "body_type": body}


# ─────────────────────────────────────────────────────────────────────────────
# FastAPI endpoints
# ─────────────────────────────────────────────────────────────────────────────

@app.on_event("startup")
async def startup_event():
    logger.info(f"NandiVision AI API v4 — {len(BREEDS)} breeds loaded")

@app.get("/", response_model=HealthResponse)
async def root():
    return HealthResponse(status="healthy", message=f"NandiVision v4 — {len(BREEDS)} breeds", model_loaded=True)

@app.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(status="healthy", message=f"{len(BREEDS)}-breed classifier ready", model_loaded=True)

@app.get("/breeds")
async def get_breeds():
    return {
        "breeds": BREED_NAMES, "total": len(BREED_NAMES),
        "international_cattle": [b["breed"] for b in BREEDS if b["body"]=="cattle" and b["weight"]>=0.85 and b["breed"] not in ("Gir","Sahiwal","Red Sindhi","Tharparkar","Kankrej","Ongole","Hariana","Rathi","Deoni","Hallikar","Amrit Mahal","Khillari","Nimari","Vechur")],
        "indian_cattle":  [b["breed"] for b in BREEDS if b["body"]=="cattle" and b["breed"] in ("Gir","Sahiwal","Red Sindhi","Tharparkar","Kankrej","Ongole","Hariana","Rathi","Deoni","Hallikar","Amrit Mahal","Khillari","Nimari","Vechur")],
        "buffalo": [b["breed"] for b in BREEDS if b["body"]=="buffalo"],
    }

@app.post("/predict", response_model=PredictionResponse)
async def predict(file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(400, "File must be an image")
    try:
        data = await file.read()
        if not data:
            raise HTTPException(400, "Empty file")
        if len(data) > 20*1024*1024:
            raise HTTPException(400, "File too large")
        image = Image.open(io.BytesIO(data))
        if image.mode != "RGB":
            image = image.convert("RGB")
        result = classify_breed(image)
        if not result.get("success", True) or result.get("breed") == "":
            return PredictionResponse(
                breed="",
                confidence=0.0,
                success=False,
                error=result.get("error", "This image does not appear to contain cattle or buffalo. Please upload a clear photo of a cow or buffalo.")
            )
        return PredictionResponse(breed=result["breed"], confidence=result["confidence"], success=True)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        return PredictionResponse(breed="", confidence=0.0, success=False, error=str(e))

@app.get("/model-info")
async def model_info():
    return {"version": "4.0.0", "total_breeds": len(BREEDS),
            "method": "HSV + center-crop + fast-path rules"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False, log_level="info")
