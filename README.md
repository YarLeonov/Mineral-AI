# 🪨 Скажи мне, кто твой шлиф

**Автоматизированная система анализа полированных шлифов**.

## ✨ Основные возможности
- 📷 Сегментация минералов по 3 классам: обычные/тонкие срастания и тальк  
- 📊 Автоматический расчёт долей минералов и классификация руды  
- 📄 Экспорт отчётов в PDF  
- 🌐 Веб-интерфейс (Streamlit) для индивидуальной обработки  

## 🧩 Модули
- ResUnet (petroscope)  
- HAT+ResUnet (иерархические аттеншны)  
- DINOv2+ResUnet (предобученные эмбеддинги)  

## 🚀 Быстрый старт
```bash
pip install -r requirements.txt
cd petroscope-main && pip install -e .
cd ../HATs-main/EfficientSAM_token_dynamichead_logits && pip install -e .
cd ../../segmentation-loss-master/python && pip install -e .
streamlit run src/app/main.py
```

## 📁 Структура данных
./data/
└── S1_v2/
    ├── train/
    │   ├── images/   # 64 изображения
    │   └── masks/    # 7 классов: BG, Brt, Ccp, Gl, Py/Mrc, Sph, Tnt/Ttr
    └── test/
        ├── images/
        └── masks/

## ⚙️ Предварительные требования
Python 3.8+
CUDA (для GPU-ускорения)
Датасет LumenStone (S1v2)

## 📄 Лицензия
Этот проект создан в рамках hackathon "Норникель AI", все права принадлежат команде "ОгурцЫ", Леонов Я.А.