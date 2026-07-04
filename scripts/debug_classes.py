# scripts/debug_classes.py
import sys
sys.path.insert(0, 'src')

import torch
import numpy as np  # ← ДОБАВИЛ!
from models.resunet_petroscope import OreResUnet

model = OreResUnet(device='cpu')
model.eval()

x = torch.randn(1, 3, 224, 224)
with torch.no_grad():
    pred = model(x)
    pred_remap = model.remap_pred(pred)
    mask = pred_remap.squeeze().cpu().numpy()

print("✅ Unique classes in mask:", np.unique(mask))
print("📊 Class distribution:")
total = mask.size
for cls in [0, 1, 2]:
    pct = (mask == cls).sum() / total * 100
    print(f"  {cls}: {pct:.1f}%")