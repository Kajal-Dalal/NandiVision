"""Test v3 classifier with synthetic breed-representative images."""
from PIL import Image
import numpy as np, io, json, urllib3

http = urllib3.PoolManager()

def test(label, color, noise=12):
    arr = np.random.randint(
        max(0, color[0]-noise), min(255, color[0]+noise+1),
        (200, 200, 3), dtype=np.uint8)
    arr[:,:,1] = np.random.randint(
        max(0, color[1]-noise), min(255, color[1]+noise+1), (200,200))
    arr[:,:,2] = np.random.randint(
        max(0, color[2]-noise), min(255, color[2]+noise+1), (200,200))
    img = Image.fromarray(arr)
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    buf.seek(0)
    r = http.request("POST", "http://localhost:8000/predict",
                     fields={"file": ("t.jpg", buf.read(), "image/jpeg")})
    d = json.loads(r.data)
    status = "✓" if label.split("(")[1].rstrip(")") in d["breed"] else "✗"
    print(f"{status} {label:40s} → {d['breed']:18s} {d['confidence']}%")

print("\n=== NandiVision v3 Classifier Test ===\n")
# Buffaloes
test("Jet black (Murrah)",              [18, 16, 14])
test("Black+grey (Nili-Ravi)",          [30, 28, 26])
test("Dark grey-brown (Jaffarabadi)",   [65, 55, 42])
test("Grey-brown (Surti)",              [110, 95, 75])
test("Copper-brown (Bhadawari)",        [140, 85, 50])
# Cattle
test("Reddish-brown (Gir)",             [160, 90, 50])
test("Uniform red-brown (Sahiwal)",     [150, 85, 55])
test("Deep red (Red Sindhi)",           [135, 50, 38])
test("White (Tharparkar)",              [228, 222, 215])
test("Steel grey (Kankrej)",            [130, 130, 138])
test("Off-white large (Ongole)",        [235, 230, 220])
test("Fawn (Rathi)",                    [185, 145, 95])
print()
