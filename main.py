"""
WildLife Monitor - Система мониторинга дикой природы
Главный файл для запуска проекта
"""

import sys
from pathlib import Path
import argparse

# Добавление src в путь
sys.path.append(str(Path(__file__).parent / 'src'))

from detector import AnimalDetector
from stats_analyzer import StatisticsAnalyzer
from alerts import AlertSystem


def process_single_image(image_path: str, confidence: float = 0.5):
    """
    Обработка одного изображения
    
    Args:
        image_path: Путь к изображению
        confidence: Порог уверенности
    """
    print("\n" + "="*70)
    print("🦌 WILDIFE MONITOR - Детекция животных на изображении")
    print("="*70 + "\n")

    # Инициализация компонентов
    detector = AnimalDetector(confidence=confidence)
    alert_system = AlertSystem()

    # Детекция
    print(f"📸 Обрабатываем изображение: {image_path}")
    result = detector.detect(image_path)

    # Вывод результатов
    if 'error' in result:
        print(f"❌ Ошибка: {result['error']}")
        return

    print(f"\n✅ Найдено животных: {result['animals_found']}")

    if result['animals_found'] > 0:
        print("\n📊 Статистика по видам:")
        for species, count in result['species_count'].items():
            print(f"   • {species.capitalize()}: {count}")

        print(f"\n💾 Результат сохранён: {result.get('output_path', 'N/A')}")

    # Проверка алертов
    alerts = alert_system.check_detections(Path(image_path).name, result)

    if alerts:
        print(f"\n🚨 Сгенерировано алертов: {len(alerts)}")

    print("\n" + "="*70)


def process_folder(folder_path: str, confidence: float = 0.5, generate_report: bool = True):
    """
    Обработка папки с изображениями
    
    Args:
        folder_path: Путь к папке с изображениями
        confidence: Порог уверенности
        generate_report: Генерировать ли отчёты
    """
    print("\n" + "="*70)
    print("🦌 WILDIFE MONITOR - Пакетная обработка изображений")
    print("="*70 + "\n")

    # Инициализация компонентов
    detector = AnimalDetector(confidence=confidence)
    analyzer = StatisticsAnalyzer()
    alert_system = AlertSystem()

    # Поиск изображений
    folder = Path(folder_path)
    image_extensions = ['.jpg', '.jpeg', '.png', '.bmp']
    image_files = []

    for ext in image_extensions:
        image_files.extend(folder.glob(f'*{ext}'))
        image_files.extend(folder.glob(f'*{ext.upper()}'))

    if not image_files:
        print(f"❌ Изображения не найдены в папке: {folder_path}")
        return

    print(f"📂 Найдено изображений: {len(image_files)}")
    print("🔄 Начинаем обработку...\n")

    # Обработка каждого изображения
    for i, img_path in enumerate(image_files, 1):
        print(f"[{i}/{len(image_files)}] Обработка: {img_path.name}")

        # Детекция
        result = detector.detect(str(img_path))

        if 'error' not in result:
            # Добавление в статистику
            analyzer.add_detection_result(img_path.name, result)

            # Проверка алертов
            alert_system.check_detections(img_path.name, result)

            # Краткая информация
            if result['animals_found'] > 0:
                species_str = ", ".join([f"{k}({v})" for k, v in result['species_count'].items()])
                print(f"   ✅ Найдено: {result['animals_found']} животных - {species_str}")
            else:
                print(f"   ⚪ Животные не обнаружены")

    print("\n" + "-"*70)
    print("📊 ИТОГОВАЯ СТАТИСТИКА")
    print("-"*70)

    # Вывод статистики
    stats = analyzer.get_summary_statistics()
    print(f"\nОбработано изображений: {stats['total_images_processed']}")
    print(f"Изображений с животными: {stats['images_with_animals']}")
    print(f"Всего обнаружено животных: {stats['total_animals_detected']}")
    print(f"Среднее животных на фото: {stats['average_animals_per_image']}")
    print(f"Процент успешных обнаружений: {stats['detection_rate']}%")

    print("\n📋 Статистика по видам:")
    for species, count in sorted(stats['species_statistics'].items(),
                                 key=lambda x: x[1], reverse=True):
        print(f"   • {species.capitalize()}: {count}")

    # Генерация отчётов
    if generate_report:
        print("\n" + "-"*70)
        print("📄 Генерация отчётов...")
        print("-"*70 + "\n")

        # Текстовый отчёт
        analyzer.generate_report()

        # Графики
        analyzer.plot_species_distribution()
        analyzer.plot_detection_timeline()

        # CSV экспорт
        analyzer.export_to_csv()

        # JSON с результатами
        analyzer.save_results()

        # Отчёт по алертам
        if alert_system.get_all_alerts():
            alert_system.save_alerts_report()
            print(f"\n🚨 Всего алертов: {len(alert_system.get_all_alerts())}")

        print("\n✅ Все отчёты успешно сгенерированы!")

    print("\n" + "="*70)
    print("🎉 Обработка завершена!")
    print("="*70 + "\n")


def main():
    """Главная функция с CLI интерфейсом"""
    parser = argparse.ArgumentParser(
        description='WildLife Monitor - Система детекции животных на фотографиях'
    )

    parser.add_argument(
        '--image', '-i',
        type=str,
        help='Путь к одному изображению для обработки'
    )

    parser.add_argument(
        '--folder', '-f',
        type=str,
        help='Путь к папке с изображениями для пакетной обработки'
    )

    parser.add_argument(
        '--confidence', '-c',
        type=float,
        default=0.5,
        help='Порог уверенности для детекции (0.0-1.0, по умолчанию 0.5)'
    )

    parser.add_argument(
        '--no-report',
        action='store_true',
        help='Не генерировать отчёты (только для папки)'
    )

    args = parser.parse_args()

    # Проверка аргументов
    if not args.image and not args.folder:
        print("\n❌ Ошибка: Необходимо указать --image или --folder\n")
        parser.print_help()
        return

    # Обработка
    if args.image:
        process_single_image(args.image, args.confidence)
    elif args.folder:
        process_folder(args.folder, args.confidence, not args.no_report)


if __name__ == "__main__":
    # Если запущено без аргументов, показываем справку
    if len(sys.argv) == 1:
        print("\n" + "="*70)
        print("🦌 WILDIFE MONITOR - Система мониторинга дикой природы")
        print("="*70)
        print("\nПримеры использования:\n")
        print("1. Обработка одного изображения:")
        print("   python main.py --image path/to/image.jpg\n")
        print("2. Обработка папки с изображениями:")
        print("   python main.py --folder path/to/folder\n")
        print("3. С настройкой порога уверенности:")
        print("   python main.py --folder path/to/folder --confidence 0.7\n")
        print("4. Без генерации отчётов:")
        print("   python main.py --folder path/to/folder --no-report\n")
        print("="*70 + "\n")
        print("Для подробной справки: python main.py --help\n")
    else:
        main()