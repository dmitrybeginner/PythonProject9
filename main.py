
import sys
from src.api_client import HHApiClient
from src.db_manager import DBManager
from src.config import config

def main():
    """
    Основная функция для загрузки данных о работодателях и вакансиях с HeadHunter,
    создания базы данных и таблиц, а также их заполнения.
    """
    # Список ID интересных нам работодателей
    employer_ids = [
        '1740',  # Яндекс
        '78638', # VK
        '3529',  # Сбер
        '84585', # Авито
        '2180',  # Ozon
        '64174', # 2ГИС
        '15478', # Альфа-Банк
        '4181',  # Тинькофф
        '3776',  # МТС
        '1057'   # Лаборатория Касперского
    ]
    db_name = 'headhunter'

    print("Получение параметров для подключения к БД...")
    try:
        params = config()
    except Exception as e:
        print(f"Ошибка при чтении конфигурационного файла: {e}")
        sys.exit(1)

    # Инициализация клиентов
    api_client = HHApiClient()
    db_manager = DBManager(params)

    print(f"Создание базы данных '{db_name}'...")
    db_manager.create_database(db_name)
    print("База данных создана.")

    print("Создание таблиц (companies, vacancies)...")
    db_manager.create_tables(db_name)
    print("Таблицы созданы.")

    print("Загрузка данных о работодателях...")
    employers_data = api_client.get_employers(employer_ids)
    if not employers_data:
        print("Не удалось загрузить данные о работодателях. Завершение работы.")
        sys.exit(1)
    print(f"Загружено {len(employers_data)} работодателей.")

    print("Загрузка данных о вакансиях...")
    vacancies_data = api_client.get_vacancies(employer_ids)
    if not vacancies_data:
        print("Не удалось загрузить данные о вакансиях. Завершение работы.")
        sys.exit(1)
    print(f"Загружено {len(vacancies_data)} вакансий.")

    print("Заполнение таблиц данными...")
    db_manager.populate_tables(db_name, employers_data, vacancies_data)
    print("Таблицы успешно заполнены.")
    print("\nПервый этап завершен. База данных готова к работе.")
    
    # Запуск интерактивного режима
    interactive_mode(db_manager, db_name)

def interactive_mode(db_manager: DBManager, db_name: str):
    """
    Запускает интерактивный режим для пользователя для выполнения запросов к БД.
    """
    print("\nИнтерактивный режим. Введите номер команды для выполнения:")
    while True:
        print("\n1. Показать список всех компаний и количество вакансий.")
        print("2. Показать список всех вакансий.")
        print("3. Показать среднюю зарплату по вакансиям.")
        print("4. Показать вакансии с зарплатой выше средней.")
        print("5. Найти вакансии по ключевому слову.")
        print("0. Выход.")

        choice = input("Ваш выбор: ").strip()

        if choice == '1':
            print("\n-- Компании и количество вакансий --")
            results = db_manager.get_companies_and_vacancy_count(db_name)
            for row in results:
                print(f"Компания: {row[0]}, Вакансий: {row[1]}")
        
        elif choice == '2':
            print("\n-- Список всех вакансий --")
            results = db_manager.get_all_vacancies(db_name)
            for row in results:
                salary_from = f"от {row[2]}" if row[2] else ""
                salary_to = f"до {row[3]}" if row[3] else ""
                salary = f"({salary_from} {salary_to}".strip() + ")" if salary_from or salary_to else "(зарплата не указана)"
                print(f"Компания: {row[0]}, Вакансия: {row[1]}, Зарплата: {salary}, Ссылка: {row[4]}")

        elif choice == '3':
            print("\n-- Средняя зарплата --")
            avg_salary = db_manager.get_avg_salary(db_name)
            print(f"Средняя зарплата по всем вакансиям: {avg_salary:.2f}")

        elif choice == '4':
            print("\n-- Вакансии с зарплатой выше средней --")
            results = db_manager.get_vacancies_with_higher_salary(db_name)
            for row in results:
                print(f"Вакансия: {row[0]}, Зарплата от: {row[1]}, Зарплата до: {row[2]}, Ссылка: {row[3]}")

        elif choice == '5':
            keyword = input("Введите ключевое слово для поиска: ").strip()
            if keyword:
                print(f"\n-- Вакансии по слову '{keyword}' --")
                results = db_manager.get_vacancies_with_keyword(db_name, keyword)
                if not results:
                    print("Вакансий не найдено.")
                for row in results:
                    print(f"Вакансия: {row[0]}, Компания: {row[1]}, Зарплата от: {row[2]}, Зарплата до: {row[3]}, Ссылка: {row[4]}")
        
        elif choice == '0':
            print("Завершение работы.")
            break
        
        else:
            print("Неверная команда. Пожалуйста, выберите номер из меню.")

if __name__ == '__main__':
    main()
