"""Главный файл для запуска News Agent."""
import argparse
import time
import schedule
from datetime import datetime
from database import init_db, SessionLocal
from orchestrator import NewsAgentOrchestrator


def run_agent():
    """Запускает агента для сбора и анализа новостей."""
    print(f"\n{'='*60}")
    print(f"⏰ Запуск агента: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")
    
    # Создаем сессию БД
    db = SessionLocal()
    
    try:
        # Создаем оркестратор и запускаем
        orchestrator = NewsAgentOrchestrator()
        stats = orchestrator.run(db)
        
        # Выводим статистику
        print("\n📊 СТАТИСТИКА ВЫПОЛНЕНИЯ")
        print("="*60)
        print(f"Статей собрано:          {stats['articles_collected']}")
        print(f"Статей обработано:       {stats['articles_processed']}")
        print(f"Возможностей найдено:    {stats['opportunities_found']}")
        print(f"  🔴 Высокий приоритет:  {stats['high_priority']}")
        print(f"  🟡 Средний приоритет:  {stats['medium_priority']}")
        print(f"  🟢 Низкий приоритет:   {stats['low_priority']}")
        print("="*60 + "\n")
        
        return stats
        
    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}")
        import traceback
        traceback.print_exc()
        return None
        
    finally:
        db.close()


def monitor_mode(interval: int):
    """
    Запускает агента в режиме мониторинга.
    
    Args:
        interval: Интервал между запусками в секундах
    """
    print(f"\n🔄 Режим мониторинга активирован")
    print(f"📅 Интервал: {interval} секунд ({interval/3600:.1f} часов)")
    print(f"Нажмите Ctrl+C для остановки\n")
    
    # Первый запуск сразу
    run_agent()
    
    # Настраиваем расписание
    schedule.every(interval).seconds.do(run_agent)
    
    # Основной цикл
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # Проверяем каждую минуту
    except KeyboardInterrupt:
        print("\n\n⏹️  Остановка мониторинга...")
        print("👋 До свидания!\n")


def main():
    """Главная функция."""
    parser = argparse.ArgumentParser(
        description="News Agent - AI агент для мониторинга грантов и RFP"
    )
    
    parser.add_argument(
        "--monitor",
        action="store_true",
        help="Запустить в режиме постоянного мониторинга"
    )
    
    parser.add_argument(
        "--interval",
        type=int,
        default=3600,
        help="Интервал между запусками в секундах (по умолчанию: 3600 = 1 час)"
    )
    
    parser.add_argument(
        "--init-db",
        action="store_true",
        help="Только инициализировать базу данных и выйти"
    )
    
    args = parser.parse_args()
    
    # Инициализация БД
    if args.init_db:
        print("🔧 Инициализация базы данных...")
        init_db()
        print("✅ База данных инициализирована!")
        return
    
    # Проверяем существование БД
    try:
        init_db()
    except Exception as e:
        print(f"❌ Ошибка инициализации БД: {e}")
        return
    
    # Запуск агента
    if args.monitor:
        monitor_mode(args.interval)
    else:
        run_agent()


if __name__ == "__main__":
    main()


