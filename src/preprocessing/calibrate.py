import sys
import cv2
sys.path.insert(0, './petroscope-main')

try:
    from petroscope.calibrate.core import IlluminationCalibrator
    print("✅ IlluminationCalibrator найден")
except Exception as e:
    print(f"⚠️ IlluminationCalibrator не найден: {e}")
    print("   → Используем заглушку")
    IlluminationCalibrator = None

def calibrate_image(image_path):
    image = cv2.imread(image_path)
    if IlluminationCalibrator:
        calibrator = IlluminationCalibrator(mirror_image='./petroscope-main/petroscope/examples/data/mirror1200.jpg')
        return calibrator.apply(image)
    else:
        print("⚠️ Калибровка не выполнена — используем оригинальное изображение")
        return image