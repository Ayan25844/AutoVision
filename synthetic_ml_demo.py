"""Synthetic training exercise only. Never use for vehicle, fault, or accident inference."""
import math
import random
def data(seed, count): rng = random.Random(seed); return [(x, int(x > 0)) for x in (rng.uniform(-1, 1) for _ in range(count))]
def sigmoid(z): return 1 / (1 + math.exp(-max(-30, min(30, z))))
def gradient(rows, w, b): return (sum((sigmoid(w*x+b)-y)*x for x,y in rows)/len(rows), sum(sigmoid(w*x+b)-y for x,y in rows)/len(rows))
rows, holdout = data(1, 400), data(2, 200)
w, b = 0.0, 0.0
for _ in range(500): dw, db = gradient(rows, w, b); w -= 0.5*dw; b -= 0.5*db
accuracy = sum((w*x+b >= 0) == bool(y) for x,y in holdout)/len(holdout)
print("Synthetic threshold exercise only. Not a vehicle, fault or crash model.")
print(f"Held-out synthetic accuracy: {accuracy:.1%}")
assert math.isfinite(w) and math.isfinite(b) and accuracy > 0.8
