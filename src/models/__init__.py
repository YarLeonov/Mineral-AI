# src/models/__init__.py
import sys
sys.path.extend(['./petroscope-main', './HATs-main/EfficientSAM_token_dynamichead_logits', './DINOv2-X-Geosciences-main'])

# Импорт основных классов
try:
    from .resunet_petroscope import OreResUnet
    print("✅ OreResUnet доступен")
except Exception as e:
    print(f"⚠️ OreResUnet не загружен: {e}")