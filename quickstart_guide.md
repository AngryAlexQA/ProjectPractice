# 🚀 Быстрый старт - WildLife Monitor

## За 5 минут до первого запуска!

### Шаг 1: Подготовка окружения (2 минуты)

```bash
# Создайте папку проекта
mkdir wildlife_monitor
cd wildlife_monitor

# Создайте виртуальное окружение
python -m venv venv

# Активируйте его
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Установите зависимости
pip install ultralytics opencv-python pillow numpy pandas matplotlib seaborn
```

### Шаг 2: Создайте структуру (1 минута)

```bash
# Создайте необходимые папки
mkdir -p src data/sample_images results/images results/reports
```

### Шаг 3: Скопируйте файлы (1 минута)

Скопируйте следующие файлы в соответствующие папки:

```
wildlife_monitor/
├── src/
│   ├── detector.py         ← Скопируйте из артефакта
│   ├── stats_analyzer.py   ← Скопируйте из артефакта
│   └── alerts.py           ← Скопируйте из артефакта
├── main.py                 ← Скопируйте из артефакта
├── requirements.txt        ← Скопируйте из артефакта
└── generate_test_data.py   ← Скопируйте из артефакта (опционально)
```

### Шаг 4: Загрузите тестовые данные (1 минута)

**Вариант A: Автоматическая загрузка**

```bash
python generate_test_data.py
```

**Вариант B: Ручная загрузка**

Поместите любые фотографии животных в папку `data/sample_images/`

### Шаг 5: Запустите! (30 секунд)

```bash
# Обработка одного изображения
python main.py --image data/sample_images/dog_1.jpg

# Или обработка всей папки
python main.py --folder data/sample_images
```

## 🎉 Готово!

Результаты будут в папках:
- `results/images/` - изображения с детекцией
- `results/reports/` - отчёты и графики

---

## 💡 Полезные команды

### Базовое использование

```bash
# Одно изображение
python main.py --image path/to/image.jpg

# Папка
python main.py --folder path/to/folder

# С высоким порогом (меньше ложных срабатываний)
python main.py --folder data/sample_images --confidence 0.7

# Без отчётов (быстрый режим)
python main.py --folder data/sample_images --no-report
```

### Работа с кодом

```python
# Простейший пример
from src.detector import AnimalDetector

detector = AnimalDetector()
result = detector.detect('image.jpg')
print(result)
```

---

## 🐛 Если что-то не работает

### Ошибка: "Module not found"

```bash
# Переустановите зависимости
pip install --upgrade -r requirements.txt
```

### Ошибка: "Model download failed"

```bash
# Очистите кеш и попробуйте снова
rm -rf ~/.cache/torch/hub/ultralytics_yolov8_*
python main.py --folder data/sample_images
```

### Медленно работает

```bash
# Используйте меньший порог уверенности
python main.py --folder data/sample_images --confidence 0.3

# Или обрабатывайте меньше изображений за раз
```

---

## 📚 Что дальше?

1. ✅ Прочитайте полный README.md для детальной информации
2. ✅ Попробуйте Jupyter Notebook (`notebooks/demo.ipynb`)
3. ✅ Экспериментируйте со своими изображениями
4. ✅ Настройте параметры под свои задачи

---

## 🤝 Нужна помощь?

- Проверьте README.md (раздел "Решение проблем")
- Убедитесь, что Python версии 3.8+
- Проверьте, что виртуальное окружение активировано
- Все зависимости установлены

**Удачи! 🦌**