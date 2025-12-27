"""
Модуль для системы оповещений о критических событиях
"""

from typing import Dict, List, Optional
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AlertSystem:
    """
    Система оповещений для мониторинга дикой природы
    
    Отправляет алерты при:
    - Обнаружении редких/опасных видов
    - Большом скоплении животных
    - Необычной активности
    """
    
    # Настройки для алертов
    RARE_SPECIES = ['elephant', 'giraffe', 'zebra', 'bear']  # Редкие виды
    DANGEROUS_SPECIES = ['bear']  # Опасные виды
    CROWD_THRESHOLD = 5  # Порог для "скопления" животных
    
    def __init__(self, enable_console_output: bool = True):
        """
        Инициализация системы алертов
        
        Args:
            enable_console_output: Выводить алерты в консоль
        """
        self.alerts = []
        self.console_output = enable_console_output
        
    def check_detections(self, image_name: str, detection_result: Dict) -> List[Dict]:
        """
        Проверка результатов детекции на критические события
        
        Args:
            image_name: Название изображения
            detection_result: Результаты детекции
            
        Returns:
            Список сгенерированных алертов
        """
        current_alerts = []
        
        # Проверка на редкие виды
        rare_alerts = self._check_rare_species(image_name, detection_result)
        current_alerts.extend(rare_alerts)
        
        # Проверка на опасные виды
        danger_alerts = self._check_dangerous_species(image_name, detection_result)
        current_alerts.extend(danger_alerts)
        
        # Проверка на скопление животных
        crowd_alerts = self._check_crowd(image_name, detection_result)
        current_alerts.extend(crowd_alerts)
        
        # Сохранение алертов
        self.alerts.extend(current_alerts)
        
        # Вывод в консоль
        if self.console_output:
            for alert in current_alerts:
                self._print_alert(alert)
        
        return current_alerts
    
    def _check_rare_species(self, image_name: str, detection_result: Dict) -> List[Dict]:
        """Проверка на обнаружение редких видов"""
        alerts = []
        species_count = detection_result.get('species_count', {})
        
        for species, count in species_count.items():
            if species in self.RARE_SPECIES:
                alert = {
                    'type': 'RARE_SPECIES',
                    'severity': 'HIGH',
                    'image': image_name,
                    'timestamp': datetime.now().isoformat(),
                    'species': species,
                    'count': count,
                    'message': f"⚠️ РЕДКИЙ ВИД: Обнаружен {species} ({count} особь/особей)"
                }
                alerts.append(alert)
        
        return alerts
    
    def _check_dangerous_species(self, image_name: str, detection_result: Dict) -> List[Dict]:
        """Проверка на обнаружение опасных видов"""
        alerts = []
        species_count = detection_result.get('species_count', {})
        
        for species, count in species_count.items():
            if species in self.DANGEROUS_SPECIES:
                alert = {
                    'type': 'DANGEROUS_SPECIES',
                    'severity': 'CRITICAL',
                    'image': image_name,
                    'timestamp': datetime.now().isoformat(),
                    'species': species,
                    'count': count,
                    'message': f"🚨 ОПАСНОСТЬ: Обнаружен {species} ({count} особь/особей)! Требуется осторожность!"
                }
                alerts.append(alert)
        
        return alerts
    
    def _check_crowd(self, image_name: str, detection_result: Dict) -> List[Dict]:
        """Проверка на скопление животных"""
        alerts = []
        total_animals = detection_result.get('animals_found', 0)
        species_count = detection_result.get('species_count', {})
        
        # Общее скопление
        if total_animals >= self.CROWD_THRESHOLD:
            species_list = ", ".join([f"{k} ({v})" for k, v in species_count.items()])
            alert = {
                'type': 'CROWD_DETECTED',
                'severity': 'MEDIUM',
                'image': image_name,
                'timestamp': datetime.now().isoformat(),
                'total_animals': total_animals,
                'species_breakdown': species_count,
                'message': f"📊 СКОПЛЕНИЕ: Обнаружено {total_animals} животных. Виды: {species_list}"
            }
            alerts.append(alert)
        
        # Скопление одного вида
        for species, count in species_count.items():
            if count >= self.CROWD_THRESHOLD:
                alert = {
                    'type': 'SPECIES_CROWD',
                    'severity': 'MEDIUM',
                    'image': image_name,
                    'timestamp': datetime.now().isoformat(),
                    'species': species,
                    'count': count,
                    'message': f"📊 СКОПЛЕНИЕ ВИДА: {count} особей вида {species}"
                }
                alerts.append(alert)
        
        return alerts
    
    def _print_alert(self, alert: Dict):
        """Вывод алерта в консоль с форматированием"""
        severity_colors = {
            'CRITICAL': '🔴',
            'HIGH': '🟡',
            'MEDIUM': '🔵',
            'LOW': '⚪'
        }
        
        color = severity_colors.get(alert['severity'], '⚪')
        print(f"\n{color} ALERT [{alert['severity']}] {color}")
        print(f"Тип: {alert['type']}")
        print(f"Изображение: {alert['image']}")
        print(f"Время: {alert['timestamp']}")
        print(f"Сообщение: {alert['message']}")
        print("-" * 60)
    
    def get_all_alerts(self) -> List[Dict]:
        """Получение всех алертов"""
        return self.alerts
    
    def get_alerts_by_severity(self, severity: str) -> List[Dict]:
        """
        Получение алертов по уровню серьёзности
        
        Args:
            severity: CRITICAL, HIGH, MEDIUM, LOW
        """
        return [a for a in self.alerts if a['severity'] == severity]
    
    def get_alerts_by_type(self, alert_type: str) -> List[Dict]:
        """
        Получение алертов по типу
        
        Args:
            alert_type: RARE_SPECIES, DANGEROUS_SPECIES, CROWD_DETECTED, etc.
        """
        return [a for a in self.alerts if a['type'] == alert_type]
    
    def save_alerts_report(self, output_path: str = 'results/reports/alerts_report.txt'):
        """
        Сохранение отчёта по алертам
        
        Args:
            output_path: Путь для сохранения отчёта
        """
        from pathlib import Path
        
        if not self.alerts:
            print("Нет алертов для сохранения")
            return
        
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("=" * 70 + "\n")
            f.write("ОТЧЁТ ПО АЛЕРТАМ СИСТЕМЫ МОНИТОРИНГА\n")
            f.write("=" * 70 + "\n\n")
            
            f.write(f"Всего алертов: {len(self.alerts)}\n")
            f.write(f"Дата генерации: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # Группировка по серьёзности
            for severity in ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']:
                severity_alerts = self.get_alerts_by_severity(severity)
                if severity_alerts:
                    f.write("-" * 70 + "\n")
                    f.write(f"{severity} ALERTS ({len(severity_alerts)})\n")
                    f.write("-" * 70 + "\n")
                    for alert in severity_alerts:
                        f.write(f"\nИзображение: {alert['image']}\n")
                        f.write(f"Время: {alert['timestamp']}\n")
                        f.write(f"Тип: {alert['type']}\n")
                        f.write(f"Сообщение: {alert['message']}\n")
            
            f.write("\n" + "=" * 70 + "\n")
        
        print(f"Отчёт по алертам сохранён: {output_path}")
    
    def clear_alerts(self):
        """Очистка всех алертов"""
        self.alerts = []
        logger.info("Все алерты очищены")
    
    def configure_thresholds(self, crowd_threshold: Optional[int] = None,
                            rare_species: Optional[List[str]] = None,
                            dangerous_species: Optional[List[str]] = None):
        """
        Настройка параметров системы алертов
        
        Args:
            crowd_threshold: Новый порог для скопления
            rare_species: Новый список редких видов
            dangerous_species: Новый список опасных видов
        """
        if crowd_threshold is not None:
            self.CROWD_THRESHOLD = crowd_threshold
            logger.info(f"Порог скопления изменён на: {crowd_threshold}")
        
        if rare_species is not None:
            self.RARE_SPECIES = rare_species
            logger.info(f"Список редких видов обновлён: {rare_species}")
        
        if dangerous_species is not None:
            self.DANGEROUS_SPECIES = dangerous_species
            logger.info(f"Список опасных видов обновлён: {dangerous_species}")


# Пример использования
if __name__ == "__main__":
    alert_system = AlertSystem()
    print("Система алертов готова к работе!")
    print(f"Редкие виды: {alert_system.RARE_SPECIES}")
    print(f"Опасные виды: {alert_system.DANGEROUS_SPECIES}")
    print(f"Порог скопления: {alert_system.CROWD_THRESHOLD}")
