# src/app/main.py (абсолютные импорты — ОБЯЗАТЕЛЬНО)
import sys
import os

# Получаем путь к текущему файлу (src/app/main.py)
current_dir = os.path.dirname(__file__)
# Путь к project/
project_dir = os.path.dirname(current_dir)
# Добавляем project/ в путь (для импорта src.models)
sys.path.insert(0, project_dir)
# Добавляем project/src/ в путь (для импорта src.postprocessing)
sys.path.insert(0, os.path.join(project_dir, 'src'))

import streamlit as st
import torch
import numpy as np
from PIL import Image

from models.resunet_petroscope import OreResUnet

# --- Page Config ---
st.set_page_config(layout="wide", page_title="Mineral AI", page_icon="🔬")
st.title("🔬 Mineral AI: Скажи мне, кто твой шлиф")

# Загрузка модели
@st.cache_resource
def load_model():
    return OreResUnet(pretrained_path=None, device='auto')  # ← автоопределение!

model = load_model()
st.success("✅ Модель загружена!")

# UI
uploaded_file = st.file_uploader("Загрузите изображение шлифа", type=['png', 'jpg', 'jpeg', 'tif', 'tiff'])

if uploaded_file:
    image = Image.open(uploaded_file).convert("RGB")

    # === Инференс ===
    img_array = np.array(image) / 255.0
    img_tensor = torch.tensor(img_array.transpose(2, 0, 1), dtype=torch.float32).unsqueeze(0)

    with torch.no_grad():
        pred = model(img_tensor)
        pred_remap = model.remap_pred(pred)
        mask = pred_remap.squeeze().cpu().numpy()

    # === ВЫНЕСТИ metrics и conclusion из try/except — чтобы были доступны для PDF ===
    from postprocessing.export import create_overlay
    from postprocessing.metrics import compute_metrics, classify_ore

    overlay = create_overlay(image, mask)
    metrics = compute_metrics(mask)
    conclusion = classify_ore(metrics)

    # === Визуализация и метрики ===
    try:
        # === Строка 1: Исходное и сегментированное фото ===
        col1, col2 = st.columns(2)
        with col1:
            st.image(image, caption="Исходное изображение", use_container_width=True)
        with col2:
            st.image(overlay, caption="Результат сегментации", use_container_width=True)
        
        # === Легенда (под изображениями) ===
        st.markdown("""
        ---
        **📌 Легенда:**\n\n 
        🟢 Зелёный — обычные срастания          🔴 Красный — тонкие срастания          🔵 Синий — тальк  
        """)

        # === Строка 2: Таблица ===
        st.dataframe({
            'Класс': ['Обычные', 'Тонкие', 'Тальк'],
            'Доля, %': [metrics['ordinary'], metrics['thin'], metrics['talc']]
        }, use_container_width=True)
        st.success(f"**Заключение:** {conclusion}")
    except Exception as e:
        st.error(f"❌ Ошибка визуализации: {e}")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots()
        ax.imshow(mask, cmap='viridis')
        st.pyplot(fig)

    # === Экспорт — теперь metrics и conclusion ОБЯЗАТЕЛЬНО определены ===
    if st.button("Скачать отчёт"):
        try:
            from postprocessing.export import generate_pdf_report
            pdf_path = generate_pdf_report(np.array(image), mask, metrics, conclusion)
            with open(pdf_path, "rb") as f:
                st.download_button("📄 PDF", f, "report.pdf")
        except Exception as e:
            st.error(f"❌ Ошибка экспорта: {e}")