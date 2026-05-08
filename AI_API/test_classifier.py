from PIL import Image
import numpy as np, io, json, urllib3

http = urllib3.PoolManager()

tests = [
    ("Black (Murrah buffalo)",      [20, 18, 15]),
    ("White/grey (Tharparkar)",     [230, 225, 220]),
    ("Reddish-brown (Gir cattle)",  [160, 90, 50]),
    ("Deep red (Red Sindhi)",       [140, 55, 40]),
    ("Light brown (Rathi)",         [180, 130, 80]),
    ("Grey (Kankrej)",              [130, 130, 135]),
]

for label, color in tests:
    arr = np.zeros((200, 200, 3), dtype=np.uint8)
    arr[:, :] = color
    img = Image.fromarray(arr)
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    buf.seek(0)
    r = http.request("POST", "http://localhost:8000/predict",
                     fields={"file": ("t.jpg", buf.read(), "image/jpeg")})
    d = json.loads(r.data)
    print(f"{label:35s} -> {d['breed']:15s} {d['confidence']}%")
