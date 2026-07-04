```markdown
# 🚀 Быстрый старт

## 1. Установка зависимостей
```bash
python.exe -m pip install --upgrade pip
pip install -r requirements.txt
cd ..\petroscope-main
pip install -e .
cd ..\HATs-main\EfficientSAM_token_dynamichead_logits
pip install -e .
cd ..\..\segmentation-loss-master
pip install -e .
```

## 2. Подготовка данных
Скопируйте ./LumenStone/S1_v2 → ./data/S1_v2

## 3. Запуск интерфейса
```bash
streamlit run src/app/main.py
```

## 4. Веб-интерфейс откроется в браузере
Откройте http://localhost:8501, загрузите изображение шлифа и получите:

Цветовую сегментацию
Процентное соотношение классов
Текстовое заключение о типе руды