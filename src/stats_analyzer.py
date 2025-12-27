"""
Модуль для анализа и визуализации статистики обнаружений
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from typing import List, Dict
import json
from datetime import datetime

# Настройка стиля графиков
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)


class StatisticsAnalyzer:
    """
    Класс для анализа результатов детекции и генерации отчётов
    """
    
    def __init__(self):
        """Инициализация анализатора"""
        self.results_data = []
        
    def add_detection_result(self, image_name: str, detection_result: Dict):
        """
        Добавление результата детекции для анализа
        
        Args:
            image_name: Название изображения
            detection_result: Словарь с результатами детекции
        """
        self.results_data.append({
            'image': image_name,
            'timestamp': datetime.now().isoformat(),
            'animals_found': detection_result.get('animals_found', 0),
            'species_count': detection_result.get('species_count', {}),
            'detections': detection_result.get('detections', [])
        })
    
    def get_summary_statistics(self) -> Dict:
        """
        Получение сводной статистики
        
        Returns:
            Словарь со статистикой
        """
        if not self.results_data:
            return {'error': 'No data available'}
        
        # Общая статистика
        total_images = len(self.results_data)
        total_animals = sum(r['animals_found'] for r in self.results_data)
        images_with_animals = sum(1 for r in self.results_data if r['animals_found'] > 0)
        
        # Статистика по видам
        species_total = {}
        for result in self.results_data:
            for species, count in result['species_count'].items():
                species_total[species] = species_total.get(species, 0) + count
        
        # Средняя уверенность
        all_confidences = []
        for result in self.results_data:
            for detection in result['detections']:
                all_confidences.append(detection['confidence'])
        
        avg_confidence = sum(all_confidences) / len(all_confidences) if all_confidences else 0
        
        return {
            'total_images_processed': total_images,
            'images_with_animals': images_with_animals,
            'total_animals_detected': total_animals,
            'average_animals_per_image': round(total_animals / total_images, 2),
            'species_statistics': species_total,
            'average_confidence': round(avg_confidence, 3),
            'detection_rate': round(images_with_animals / total_images * 100, 2)
        }
    
    def plot_species_distribution(self, save_path: str = 'results/reports/species_distribution.png'):
        """
        График распределения видов животных
        
        Args:
            save_path: Путь для сохранения графика
        """
        stats = self.get_summary_statistics()
        species_data = stats.get('species_statistics', {})
        
        if not species_data:
            print("Нет данных для визуализации")
            return
        
        # Создание графика
        fig, ax = plt.subplots(figsize=(10, 6))
        species = list(species_data.keys())
        counts = list(species_data.values())
        
        bars = ax.bar(species, counts, color='steelblue', edgecolor='navy', alpha=0.7)
        
        # Добавление значений на столбцы
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(height)}',
                   ha='center', va='bottom', fontsize=12, fontweight='bold')
        
        ax.set_xlabel('Виды животных', fontsize=12, fontweight='bold')
        ax.set_ylabel('Количество обнаружений', fontsize=12, fontweight='bold')
        ax.set_title('Распределение обнаруженных животных по видам', 
                    fontsize=14, fontweight='bold', pad=20)
        ax.grid(axis='y', alpha=0.3)
        
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        # Сохранение
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"График сохранён: {save_path}")
        plt.close()
    
    def plot_detection_timeline(self, save_path: str = 'results/reports/detection_timeline.png'):
        """
        График обнаружений по времени
        
        Args:
            save_path: Путь для сохранения графика
        """
        if not self.results_data:
            print("Нет данных для визуализации")
            return
        
        # Подготовка данных
        image_numbers = list(range(1, len(self.results_data) + 1))
        animals_counts = [r['animals_found'] for r in self.results_data]
        
        # Создание графика
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.plot(image_numbers, animals_counts, marker='o', linewidth=2, 
               markersize=8, color='forestgreen', label='Животные на фото')
        ax.fill_between(image_numbers, animals_counts, alpha=0.3, color='forestgreen')
        
        ax.set_xlabel('Номер изображения', fontsize=12, fontweight='bold')
        ax.set_ylabel('Количество животных', fontsize=12, fontweight='bold')
        ax.set_title('Динамика обнаружений животных', 
                    fontsize=14, fontweight='bold', pad=20)
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        # Сохранение
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"График сохранён: {save_path}")
        plt.close()
    
    def generate_report(self, output_path: str = 'results/reports/detection_report.txt'):
        """
        Генерация текстового отчёта
        
        Args:
            output_path: Путь для сохранения отчёта
        """
        stats = self.get_summary_statistics()
        
        report_lines = [
            "=" * 60,
            "ОТЧЁТ ПО МОНИТОРИНГУ ДИКОЙ ПРИРОДЫ",
            "=" * 60,
            f"\nДата генерации: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "\n" + "-" * 60,
            "ОБЩАЯ СТАТИСТИКА",
            "-" * 60,
            f"Обработано изображений: {stats['total_images_processed']}",
            f"Изображений с животными: {stats['images_with_animals']}",
            f"Всего обнаружено животных: {stats['total_animals_detected']}",
            f"Среднее количество животных на фото: {stats['average_animals_per_image']}",
            f"Процент успешных обнаружений: {stats['detection_rate']}%",
            f"Средняя уверенность модели: {stats['average_confidence']}",
            "\n" + "-" * 60,
            "СТАТИСТИКА ПО ВИДАМ",
            "-" * 60
        ]
        
        # Добавление статистики по видам
        for species, count in sorted(stats['species_statistics'].items(), 
                                     key=lambda x: x[1], reverse=True):
            report_lines.append(f"{species.capitalize()}: {count}")
        
        report_lines.extend([
            "\n" + "-" * 60,
            "ДЕТАЛЬНАЯ ИНФОРМАЦИЯ ПО ИЗОБРАЖЕНИЯМ",
            "-" * 60
        ])
        
        # Детальная информация по каждому изображению
        for i, result in enumerate(self.results_data, 1):
            report_lines.append(f"\n{i}. {result['image']}")
            report_lines.append(f"   Найдено животных: {result['animals_found']}")
            if result['species_count']:
                species_str = ", ".join([f"{k}: {v}" for k, v in result['species_count'].items()])
                report_lines.append(f"   Виды: {species_str}")
        
        report_lines.append("\n" + "=" * 60)
        
        # Сохранение отчёта
        report_text = "\n".join(report_lines)
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report_text)
        
        print(f"Отчёт сохранён: {output_path}")
        return report_text
    
    def export_to_csv(self, output_path: str = 'results/reports/detections.csv'):
        """
        Экспорт результатов в CSV
        
        Args:
            output_path: Путь для сохранения CSV файла
        """
        if not self.results_data:
            print("Нет данных для экспорта")
            return
        
        # Подготовка данных для DataFrame
        rows = []
        for result in self.results_data:
            for detection in result['detections']:
                rows.append({
                    'image': result['image'],
                    'timestamp': result['timestamp'],
                    'species': detection['class'],
                    'confidence': detection['confidence'],
                    'bbox': str(detection['bbox'])
                })
        
        # Создание DataFrame и сохранение
        df = pd.DataFrame(rows)
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, index=False, encoding='utf-8')
        print(f"Данные экспортированы в CSV: {output_path}")
    
    def save_results(self, output_path: str = 'results/reports/results.json'):
        """
        Сохранение всех результатов в JSON
        
        Args:
            output_path: Путь для сохранения JSON файла
        """
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.results_data, f, indent=2, ensure_ascii=False)
        
        print(f"Результаты сохранены в JSON: {output_path}")


# Пример использования
if __name__ == "__main__":
    analyzer = StatisticsAnalyzer()
    print("Анализатор статистики готов к работе!")
