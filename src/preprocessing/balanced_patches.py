import sys
sys.path.insert(0, './petroscope-main')

try:
    from petroscope.segmentation.balancer import SelfBalancingDataset
    print("✅ SelfBalancingDataset найден")
except Exception as e:
    print(f"⚠️ SelfBalancingDataset не найден: {e}")
    print("   → Используем заглушку")
    SelfBalancingDataset = None

def create_balanced_dataset():
    if SelfBalancingDataset:
        return SelfBalancingDataset(
            image_dir='./data/S1_v2/train/images',
            mask_dir='./data/S1_v2/train/masks',
            patch_size=(512, 512),
            n_patches=4000,
            class_names=['BG', 'Brt', 'Ccp', 'Gl', 'Py/Mrc', 'Sph', 'Tnt/Ttr'],
            bg_percent=0.8
        )
    else:
        print("⚠️ SelfBalancingDataset не установлен — пропускаем балансировку")
        return None