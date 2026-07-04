# scripts/create_zip.ps1
Write-Host ""
Write-Host "========================================================================" -ForegroundColor Cyan
Write-Host "📦 ГЕНЕРАЦИЯ ZIP-АРХИВА (PowerShell)" -ForegroundColor Cyan
Write-Host "========================================================================" -ForegroundColor Cyan
Write-Host ""

# 1. Установка локальных пакетов
Write-Host "[1/3] Установка локальных пакетов..." -ForegroundColor Yellow

# petroscope
cd ..\petroscope-main
pip install -e .
Write-Host "✅ petroscope установлен" -ForegroundColor Green

# HATs (EfficientSAM)
cd ..\HATs-main\EfficientSAM_token_dynamichead_logits
pip install -e .
Write-Host "✅ HATs (EfficientSAM) установлен" -ForegroundColor Green

# segmentation-loss (ВАЖНО: без 'python')
cd ..\..\segmentation-loss-master
pip install -e .
Write-Host "✅ segmentation-loss установлен" -ForegroundColor Green

# 2. Переход обратно в project
cd ..\..\project

# 3. Создание архива
Write-Host ""
Write-Host "[2/3] Формирование архива..." -ForegroundColor Yellow

# Создаём Python-скрипт для архивации
@"
import os, zipfile
from pathlib import Path

project_dir = Path(r".")
output = Path(r"./project/hackathon-solution.zip")
exclude_dirs = {"__pycache__", ".git", ".idea", "tmp", ".gigacode", ".github", ".vscode"}
exclude_ext = {".log", ".pyc", ".h5", ".pkl", ".ipynb", ".png", ".jpg", ".jpeg"}

output.parent.mkdir(exist_ok=True)

with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as zf:
    for root, dirs, files in os.walk(project_dir):
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        for file in files:
            filepath = Path(root) / file
            if filepath.suffix.lower() in exclude_ext:
                continue
            if any(repo in str(filepath) for repo in ["petroscope-main", "HATs-main", "segmentation-loss-master", "DINOv2-X-Geosciences-main"]):
                continue
            arcname = filepath.relative_to(project_dir.parent)
            zf.write(filepath, arcname)

print(f"✅ Архив сохранён: {output}")
print(f"📊 Размер: {output.stat().st_size / 1024 / 1024:.1f} MB")
"@ | Out-File -Encoding UTF8 create_zip_script.py

python create_zip_script.py
Remove-Item create_zip_script.py

Write-Host ""
Write-Host "========================================================================" -ForegroundColor Cyan
Write-Host "✅ Готово! Архив: project\hackathon-solution.zip" -ForegroundColor Green
Write-Host "========================================================================" -ForegroundColor Cyan
Write-Host ""