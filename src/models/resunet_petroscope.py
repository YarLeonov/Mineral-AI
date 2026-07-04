# src/models/resunet_petroscope.py
import sys
import os
import torch
import torch.nn as nn

# 🔑 Добавляем petroscope-main в путь (как в рабочем коде)
current_dir = os.path.dirname(__file__)
project_dir = os.path.dirname(current_dir)
petroscope_path = os.path.join(project_dir, 'petroscope-main')
if os.path.exists(petroscope_path):
    sys.path.insert(0, petroscope_path)
    print(f"✅ Petroscope path added: {petroscope_path}")
else:
    print(f"⚠️ Petroscope не найден: {petroscope_path}, используем встроенную модель")

try:
    from petroscope.segmentation.models.resunet.model import ResUNet
    print("✅ petroscope.ResUNet загружен")
except Exception as e:
    print(f"⚠️ petroscope.ResUNet не найден: {e}, используем встроенную модель")
    # Fallback на ваш встроенный ResUNet (без изменений — уже есть выше)
    import torch.nn.functional as F

    class ResNetBlock(nn.Module):
        def __init__(self, in_channels, out_channels, stride=1):
            super().__init__()
            self.conv1 = nn.Conv2d(in_channels, out_channels, kernel_size=3, stride=stride, padding=1, bias=False)
            self.bn1 = nn.BatchNorm2d(out_channels)
            self.conv2 = nn.Conv2d(out_channels, out_channels, kernel_size=3, stride=1, padding=1, bias=False)
            self.bn2 = nn.BatchNorm2d(out_channels)
            self.shortcut = nn.Sequential()
            if stride != 1 or in_channels != out_channels:
                self.shortcut = nn.Sequential(
                    nn.Conv2d(in_channels, out_channels, kernel_size=1, stride=stride, bias=False),
                    nn.BatchNorm2d(out_channels)
                )
        def forward(self, x):
            out = F.relu(self.bn1(self.conv1(x)))
            out = self.bn2(self.conv2(out))
            out += self.shortcut(x)
            return F.relu(out)

    class ResUNet(nn.Module):
        def __init__(self, n_classes=7, device='cpu', pretrained=False, backbone='resnet18'):
            super().__init__()
            self.device = device
            self.n_classes = n_classes
            self.conv1 = nn.Conv2d(3, 64, kernel_size=7, stride=2, padding=3, bias=False)
            self.bn1 = nn.BatchNorm2d(64)
            self.layer1 = self._make_layer(64, 64, 2, stride=1)
            self.layer2 = self._make_layer(64, 128, 2, stride=2)
            self.layer3 = self._make_layer(128, 256, 2, stride=2)
            self.layer4 = self._make_layer(256, 512, 2, stride=2)
            self.upconv4 = nn.ConvTranspose2d(512, 256, kernel_size=2, stride=2)
            self.dec4 = self._make_layer(512, 256, 2, stride=1)
            self.upconv3 = nn.ConvTranspose2d(256, 128, kernel_size=2, stride=2)
            self.dec3 = self._make_layer(256, 128, 2, stride=1)
            self.upconv2 = nn.ConvTranspose2d(128, 64, kernel_size=2, stride=2)
            self.dec2 = self._make_layer(128, 64, 2, stride=1)
            self.upconv1 = nn.ConvTranspose2d(64, 32, kernel_size=2, stride=2)
            self.dec1 = self._make_layer(64, 32, 2, stride=1)
            self.final_conv = nn.Conv2d(32, n_classes, kernel_size=1)
            self.to(device)
        def _make_layer(self, in_ch, out_ch, blocks, stride=1):
            layers = [ResNetBlock(in_ch, out_ch, stride)]
            for _ in range(1, blocks):
                layers.append(ResNetBlock(out_ch, out_ch))
            return nn.Sequential(*layers)
        def forward(self, x):
            x = F.relu(self.bn1(self.conv1(x)))
            e1 = self.layer1(x)
            e2 = self.layer2(e1)
            e3 = self.layer3(e2)
            e4 = self.layer4(e3)
            d4 = self.upconv4(e4)
            d4 = torch.cat([d4, e3], dim=1)
            d4 = self.dec4(d4)
            d3 = self.upconv3(d4)
            d3 = torch.cat([d3, e2], dim=1)
            d3 = self.dec3(d3)
            d2 = self.upconv2(d3)
            d2 = torch.cat([d2, e1], dim=1)
            d2 = self.dec2(d2)
            d1 = self.upconv1(d2)
            out = self.final_conv(d1)
            return out

# === Основной класс OreResUnet ===
class OreResUnet(nn.Module):
    def __init__(self, pretrained_path=None, device='auto'):
        super().__init__()
        
        # 🔧 Автоопределение устройства
        if device == 'auto':
            device = 'cuda' if torch.cuda.is_available() else 'cpu'
            print(f"⚡ Устройство: {device.upper()}")

        self.model = ResUNet(
            n_classes=7,
            device=device,
            pretrained=False,
            backbone='resnet18'
        )
        self.n_classes = 7

    def forward(self, x):
        out = self.model.model(x)  # 🔑 КЛЮЧЕВОЕ ИСПРАВЛЕНИЕ — как в рабочем коде
        return out

    def remap_pred(self, pred):
        # Убираем batch [1, 7, H, W] → [7, H, W]
        if pred.dim() == 4 and pred.shape[0] == 1:
            pred = pred.squeeze(0)
        
        # Вычисляем argmax по 7 каналам
        pred_cls = torch.argmax(pred, dim=0)  # → [H, W] с классами 0..6
        
        # Группировка — 0,2,4 → 0 (обычные), 1,3 → 1 (тонкие), 5,6 → 2 (тальк)
        h, w = pred_cls.shape
        mapped = torch.zeros(h, w, dtype=torch.long, device=pred.device)
        
        mask_ordinary = (pred_cls == 0) | (pred_cls == 2) | (pred_cls == 4)
        mask_thin = (pred_cls == 1) | (pred_cls == 3)
        mask_talc = (pred_cls == 5) | (pred_cls == 6)
        
        mapped[mask_ordinary] = 0
        mapped[mask_thin] = 1
        mapped[mask_talc] = 2
        
        return mapped