import uvicorn
import webbrowser
from pathlib import Path
import sys

def check_dependencies():
    backend_dir = Path("backend")
    frontend_dir = Path("frontend")
    
    if not backend_dir.exists():
        print("Ошибка: папка 'backend' не найдена!")
        print("Создайте структуру проекта как указано в README.md")
        return False
    
    if not frontend_dir.exists():
        print("Предупреждение: папка 'frontend' не найдена!")
        print("Создаю необходимую структуру...")
        
        (frontend_dir / "static" / "css").mkdir(parents=True, exist_ok=True)
        (frontend_dir / "static" / "js").mkdir(parents=True, exist_ok=True)
        (frontend_dir / "static" / "images").mkdir(parents=True, exist_ok=True)
        (frontend_dir / "templates").mkdir(parents=True, exist_ok=True)
    
    for dir_name in ["uploads", "results", "reports"]:
        (backend_dir / dir_name).mkdir(exist_ok=True)
    
    html_template = frontend_dir / "templates" / "index.html"
    if not html_template.exists():
        print("Ошибка: файл frontend/templates/index.html не найден!")
        return False
    
    css_file = frontend_dir / "static" / "css" / "style.css"
    js_file = frontend_dir / "static" / "js" / "index.js"
    
    if not css_file.exists() or not js_file.exists():
        print("Ошибка: не найдены файлы стилей или JavaScript!")
        return False
    
    return True

def main():
    print("=" * 60)
    print("Мониторинг коров на ферме")
    print("=" * 60)
    
    if not check_dependencies():
        print("\nПожалуйста, убедитесь что все файлы на своих местах.")
        sys.exit(1)
    
    print("Проверка зависимостей пройдена!")
    print("Структура проекта в порядке!")
    
    print("\nЗапуск веб-сервера...")
    print("Сервер будет доступен по адресу: http://localhost:8000")
    print("Пожалуйста, подождите загрузку модели YOLOv8...")
    print("\nДля остановки сервера нажмите Ctrl+C")
    print("=" * 60)
    
    try:
        webbrowser.open("http://localhost:8000")
        print("Браузер будет открыт автоматически...")
    except:
        print("Откройте браузер и перейдите по адресу: http://localhost:8000")
    
    try:
        uvicorn.run(
            "backend.app.main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n\nСервер остановлен пользователем")
    except Exception as e:
        print(f"\nОшибка запуска сервера: {e}")

if __name__ == "__main__":
    main()