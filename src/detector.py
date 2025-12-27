"""
Модуль для детекции животных на изображениях
Использует предобученную модель YOLOv8
"""

from ultralytics import YOLO
import cv2
import numpy as np
from pathlib import Path
from typing import List, Dict, Tuple, Optional
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AnimalDetector:
    """
    Класс для детекции животных на фотографиях
    
    Attributes:
        model: Предобученная модель YOLOv8
        confidence_threshold: Порог уверенности для детекции (0-1)
        animal_classes: Список классов животных из COCO dataset
    """
    
    # Классы животных в датасете COCO (индексы и названия)
    ANIMAL_CLASSES = {
        14: 'bird', 15: 'cat', 16: 'dog', 17: 'horse', 
        18: 'sheep', 19: 'cow', 20: 'elephant', 21: 'bear',
        22: 'zebra', 23: 'giraffe'
    }
    
    def __init__(self, model_path: str = 'yolov8n.pt', confidence: float = 0.5):
        """
        Инициализация детектора
        
        Args:
            model_path: Путь к файлу модели (по умолчанию загрузит автоматически)
            confidence: Минимальный порог уверенности для детекции
        """
        logger.info(f"Загрузка модели: {model_path}")
        self.model = YOLO(model_path)
        self.confidence_threshold = confidence
        logger.info("Модель успешно загружена!")
        
    def detect(self, image_path: str, save_result: bool = True, 
               output_dir: str = 'results/images') -> Dict:
        """
        Обнаружение животных на изображении
        
        Args:
            image_path: Путь к изображению
            save_result: Сохранять ли результат с рамками
            output_dir: Директория для сохранения результатов
            
        Returns:
            Словарь с результатами детекции
        """
        logger.info(f"Обработка изображения: {image_path}")
        
        # Проверка существования файла
        if not Path(image_path).exists():
            logger.error(f"Файл не найден: {image_path}")
            return {'error': 'File not found'}
        
        # Запуск детекции
        results = self.model(image_path, conf=self.confidence_threshold)
        
        # Обработка результатов
        detections = self._process_results(results[0])
        
        # Сохранение результата с визуализацией
        if save_result and detections['animals_found'] > 0:
            output_path = self._save_annotated_image(
                results[0], image_path, output_dir
            )
            detections['output_path'] = output_path
        
        logger.info(f"Найдено животных: {detections['animals_found']}")
        return detections
    
    def detect_batch(self, image_paths: List[str], 
                     output_dir: str = 'results/images') -> List[Dict]:
        """
        Пакетная обработка изображений
        
        Args:
            image_paths: Список путей к изображениям
            output_dir: Директория для сохранения результатов
            
        Returns:
            Список словарей с результатами для каждого изображения
        """
        logger.info(f"Пакетная обработка: {len(image_paths)} изображений")
        results = []
        
        for img_path in image_paths:
            result = self.detect(img_path, save_result=True, output_dir=output_dir)
            results.append(result)
        
        logger.info("Пакетная обработка завершена!")
        return results
    
    def _process_results(self, result) -> Dict:
        """
        Обработка результатов детекции
        
        Args:
            result: Результат работы YOLO модели
            
        Returns:
            Словарь со статистикой обнаружений
        """
        animals_detected = []
        animal_counts = {}
        
        # Извлечение данных из результата
        boxes = result.boxes
        
        for box in boxes:
            class_id = int(box.cls[0])
            confidence = float(box.conf[0])
            
            # Проверяем, является ли объект животным
            if class_id in self.ANIMAL_CLASSES:
                animal_name = self.ANIMAL_CLASSES[class_id]
                
                animals_detected.append({
                    'class': animal_name,
                    'confidence': round(confidence, 3),
                    'bbox': box.xyxy[0].tolist()  # координаты рамки
                })
                
                # Подсчёт животных по видам
                animal_counts[animal_name] = animal_counts.get(animal_name, 0) + 1
        
        return {
            'animals_found': len(animals_detected),
            'detections': animals_detected,
            'species_count': animal_counts,
            'total_objects': len(boxes)
        }
    
    def _save_annotated_image(self, result, original_path: str, 
                             output_dir: str) -> str:
        """
        Сохранение изображения с нанесёнными рамками
        
        Args:
            result: Результат работы YOLO
            original_path: Путь к исходному изображению
            output_dir: Директория для сохранения
            
        Returns:
            Путь к сохранённому файлу
        """
        # Создание выходной директории
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        # Формирование имени выходного файла
        original_name = Path(original_path).stem
        output_path = Path(output_dir) / f"{original_name}_detected.jpg"
        
        # Получение аннотированного изображения
        annotated_img = result.plot()
        
        # Сохранение
        cv2.imwrite(str(output_path), annotated_img)
        logger.info(f"Результат сохранён: {output_path}")
        
        return str(output_path)
    
    def set_confidence_threshold(self, confidence: float):
        """
        Изменение порога уверенности
        
        Args:
            confidence: Новый порог (0-1)
        """
        if 0 <= confidence <= 1:
            self.confidence_threshold = confidence
            logger.info(f"Порог уверенности изменён на: {confidence}")
        else:
            logger.warning("Порог должен быть от 0 до 1")


# Пример использования
if __name__ == "__main__":
    # Создание детектора
    detector = AnimalDetector(confidence=0.5)
    
    # Пример детекции на одном изображении
    # result = detector.detect('path/to/your/image.jpg')
    # print(result)
    
    print("Детектор инициализирован и готов к работе!")
    print(f"Распознаваемые животные: {list(detector.ANIMAL_CLASSES.values())}")
