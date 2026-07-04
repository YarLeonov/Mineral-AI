# src/postprocessing/metrics.py
import numpy as np

def compute_metrics(mask):
    """
    Вычисляет доли классов в маске:
    0 — обычные срастания
    1 — тонкие срастания
    2 — тальк
    """
    total = mask.size
    if total == 0:
        return {'ordinary': 0.0, 'thin': 0.0, 'talc': 0.0}
    
    ordinary = (mask == 0).sum() / total * 100
    thin = (mask == 1).sum() / total * 100
    talc = (mask == 2).sum() / total * 100
    
    return {
        'ordinary': round(ordinary, 2),
        'thin': round(thin, 2),
        'talc': round(talc, 2)
    }


def classify_ore(metrics):
    """
    Классификация по геологической логике:
    - Если талька > 20% → тальковая руда
    - Если талька ≤ 20%:
      • Преобладают обычные → обычный тип
      • Если тонких > 30% → труднообогатимая
      • Иначе → обычный тип
    """
    talc = metrics['talc']
    ordinary = metrics['ordinary']
    thin = metrics['thin']

    if talc > 20:
        return f"Тальковая руда: {talc:.1f}% талька"
    elif thin > 30:
        return f"Труднообогатимая руда: {thin:.1f}% тонких срастаний"
    elif ordinary > thin:
        return f"Рядовая руда: {ordinary:.1f}% обычных срастаний"
    else:
        return f"Тонкосрастальная руда: {thin:.1f}% тонких срастаний"