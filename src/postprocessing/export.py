# src/postprocessing/export.py
import numpy as np
from PIL import Image
import os

# --- Регистрация шрифтов (один раз при импорте) ---
try:
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    # 🔍 Путь к шрифтам
    fonts_dir = os.path.join(os.path.dirname(__file__), 'fonts')
    font_regular = os.path.join(fonts_dir, 'DejaVuSans.ttf')
    font_bold = os.path.join(fonts_dir, 'DejaVuSans-Bold.ttf')

    # 📌 Регистрация шрифтов ДО использования
    if os.path.exists(font_regular) and os.path.exists(font_bold):
        pdfmetrics.registerFont(TTFont('DejaVu', font_regular))
        pdfmetrics.registerFont(TTFont('DejaVu-Bold', font_bold))
        HAS_UTF8_FONT = True
        print(f"✅ Шрифты загружены: {font_regular}, {font_bold}")
    else:
        print(f"⚠️ Шрифты не найдены: {font_regular} и/или {font_bold}, используем латиницу")
        HAS_UTF8_FONT = False
except Exception as e:
    print(f"❌ Ошибка загрузки шрифта: {e}, используем латиницу")
    HAS_UTF8_FONT = False


def create_overlay(image, mask):
    """
    Создаёт наложение сегментации на исходное изображение.
    mask: [H, W] с классами 0,1,2
    """
    image = np.array(image)
    overlay = image.copy()
    
    # 🟢 Зелёный — обычные (0), 🟥 Красный — тонкие (1), 🔵 Синий — тальк (2)
    colors = [
        [0, 255, 0],    # 0 — обычные
        [255, 0, 0],    # 1 — тонкие
        [0, 0, 255],    # 2 — тальк
    ]
    
    for cls in range(3):
        overlay[mask == cls] = colors[cls]
    
    return Image.fromarray(overlay)


def generate_pdf_report(image, mask, metrics, conclusion):
    if not HAS_UTF8_FONT:
        return generate_pdf_report_en(image, mask, metrics, conclusion)
    
    c = canvas.Canvas("report.pdf", pagesize=A4)
    c.setFont("DejaVu-Bold", 16)
    c.drawString(50, 800, "Отчёт по анализу полированного шлифа")

    y = 750
    c.drawString(50, y, f"Обычные срастания: {metrics.get('ordinary', 0):.1f}%")
    y -= 20
    c.drawString(50, y, f"Тонкие срастания: {metrics.get('thin', 0):.1f}%")
    y -= 20
    c.drawString(50, y, f"Тальк: {metrics.get('talc', 0):.1f}%")
    y -= 20

    c.setFont("DejaVu-Bold", 14)
    c.drawString(50, y - 20, "Заключение:")
    c.setFont("DejaVu", 12)
    c.drawString(50, y - 40, conclusion)
    
    c.save()
    return "report.pdf"


def generate_pdf_report_en(image, mask, metrics, conclusion):
    """Fallback на латиницу"""
    c = canvas.Canvas("report.pdf", pagesize=A4)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, 800, "Mineral Analysis Report")

    y = 750
    c.drawString(50, y, f"Ordinary sinterings: {metrics.get('ordinary', 0):.1f}%")
    y -= 20
    c.drawString(50, y, f"Thin sinterings: {metrics.get('thin', 0):.1f}%")
    y -= 20
    c.drawString(50, y, f"Talc: {metrics.get('talc', 0):.1f}%")
    y -= 20

    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y - 20, "Conclusion:")
    c.setFont("Helvetica", 12)
    c.drawString(50, y - 40, conclusion)
    
    c.save()
    return "report.pdf"