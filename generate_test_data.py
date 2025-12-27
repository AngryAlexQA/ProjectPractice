"""
Скрипт для генерации тестовых данных
Загружает примеры изображений с животными из открытых источников
"""

import requests
from pathlib import Path
import time

# URLs примеров изображений с животными (из открытых источников)
SAMPLE_IMAGES = {
    'dog_1.jpg': 'https://images.unsplash.com/photo-1543466835-00a7907e9de1?w=800',
    'cat_1.jpg': 'https://images.unsplash.com/photo-1514888286974-6c03e2ca1dba?w=800',
    'bird_1.jpg': 'https://images.unsplash.com/photo-1552728089-57bdde30beb3?w=800',
    'horse_1.jpg': 'https://images.unsplash.com/photo-1553284965-83fd3e82fa5a?w=800',
    'elephant_1.jpg': 'https://images.unsplash.com/photo-1564760055775-d63b17a55c44?w=800',
    'bear_1.jpg': 'https://images.unsplash.com/photo-1589656966895-2f33e7653819?w=800',
    'zebra_1.jpg': 'https://images.unsplash.com/photo-1501706362039-c06b2d715385?w=800',
    'giraffe_1.jpg': 'https://images.unsplash.com/photo-1547721064-da6cfb341d50?w=800',
    'cow_1.jpg': 'https://images.unsplash.com/photo-1516467508483-a7212febe31a?w=800',
    'sheep_1.jpg': 'https://images.unsplash.com/photo-1583489646395-e77d79ca9e50?w=800',
}


def download_sample_images(output_dir: str = 'data/sample_images'):
    """
    Загрузка примеров изображений для тестирования
    
    Args:
        output_dir: Директория для сохранения изображений
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    print("="*70)
    print("📥 Загрузка примеров изображений для тестирования")
    print("="*70 + "\n")
    
    success_count = 0
    
    for filename, url in SAMPLE_IMAGES.items():
        try:
            print(f"Загружаем: {filename}... ", end='')
            
            # Загрузка изображения
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            
            # Сохранение
            file_path = output_path / filename
            with open(file_path, 'wb') as f:
                f.write(response.content)
            
            print("✅")
            success_count += 1
            
            # Небольшая задержка между запросами
            time.sleep(0.5)
            
        except Exception as e:
            print(f"❌ Ошибка: {str(e)}")
    
    print(f"\n{'='*70}")
    print(f"✅ Успешно загружено: {success_count}/{len(SAMPLE_IMAGES)} изображений")
    print(f"📂 Сохранено в: {output_path.absolute()}")
    print(f"{'='*70}\n")
    
    if success_count > 0:
        print("Теперь вы можете запустить обработку:")
        print(f"   python main.py --folder {output_dir}")
        print()


def create_dummy_image_list(output_file: str = 'data/image_list.txt'):
    """
    Создание списка изображений для пакетной обработки
    
    Args:
        output_file: Путь к выходному файлу
    """
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Найти все изображения в папке sample_images
    image_dir = Path('data/sample_images')
    
    if not image_dir.exists():
        print(f"❌ Папка {image_dir} не существует. Сначала запустите download_sample_images()")
        return
    
    image_files = []
    for ext in ['.jpg', '.jpeg', '.png', '.bmp']:
        image_files.extend(image_dir.glob(f'*{ext}'))
    
    if not image_files:
        print("❌ Изображения не найдены")
        return
    
    # Сохранение списка
    with open(output_path, 'w') as f:
        for img in image_files:
            f.write(f"{img}\n")
    
    print(f"✅ Список из {len(image_files)} изображений сохранён в: {output_path}")


if __name__ == "__main__":
    print("\n🦌 WildLife Monitor - Генератор тестовых данных\n")
    
    # Загрузка примеров
    download_sample_images()
    
    # Создание списка
    # create_dummy_image_list()
