import psycopg2
from typing import Dict, Any, List

class DBManager:
    """
    Класс для работы с базой данных PostgreSQL.
    """
    def __init__(self, params: Dict[str, Any]):
        """
        Инициализирует менеджер БД.

        :param params: Параметры для подключения к БД.
        """
        self.params = params

    def create_database(self, db_name: str):
        """
        Создает новую базу данных.

        :param db_name: Имя создаваемой базы данных.
        """
        # Подключаемся к стандартной БД postgres, чтобы создать новую
        conn = psycopg2.connect(dbname='postgres', **self.params)
        conn.autocommit = True
        cur = conn.cursor()

        # Удаляем БД, если она существует, чтобы пересоздать с нуля
        cur.execute(f"DROP DATABASE IF EXISTS {db_name}")
        cur.execute(f"CREATE DATABASE {db_name}")

        cur.close()
        conn.close()

    def create_tables(self, db_name: str):
        """
        Создает таблицы companies и vacancies в указанной базе данных.

        :param db_name: Имя базы данных, в которой создаются таблицы.
        """
        conn = psycopg2.connect(dbname=db_name, **self.params)
        try:
            with conn:
                with conn.cursor() as cur:
                    # Создание таблицы companies
                    cur.execute("""
                        CREATE TABLE companies (
                            company_id INT PRIMARY KEY,
                            company_name VARCHAR(255) NOT NULL,
                            company_url TEXT
                        )
                    """)

                    # Создание таблицы vacancies
                    cur.execute("""
                        CREATE TABLE vacancies (
                            vacancy_id INT PRIMARY KEY,
                            vacancy_name VARCHAR(255) NOT NULL,
                            salary_from INT,
                            salary_to INT,
                            vacancy_url TEXT NOT NULL,
                            company_id INT REFERENCES companies(company_id) NOT NULL
                        )
                    """)
        finally:
            conn.close()

    def populate_tables(self, db_name: str, employers: List[Dict[str, Any]], vacancies: List[Dict[str, Any]]):
        """
        Заполняет таблицы companies и vacancies данными.

        :param db_name: Имя базы данных.
        :param employers: Список словарей с данными о компаниях.
        :param vacancies: Список словарей с данными о вакансиях.
        """
        conn = psycopg2.connect(dbname=db_name, **self.params)
        try:
            with conn:
                with conn.cursor() as cur:
                    # Заполнение таблицы companies
                    for employer in employers:
                        cur.execute("""
                            INSERT INTO companies (company_id, company_name, company_url)
                            VALUES (%s, %s, %s)
                            ON CONFLICT (company_id) DO NOTHING
                        """, (
                            employer['id'],
                            employer['name'],
                            employer['alternate_url']
                        ))

                    # Заполнение таблицы vacancies
                    for vacancy in vacancies:
                        salary = vacancy.get('salary')
                        salary_from = salary.get('from') if salary else None
                        salary_to = salary.get('to') if salary else None

                        cur.execute("""
                            INSERT INTO vacancies (vacancy_id, vacancy_name, salary_from, salary_to, vacancy_url, company_id)
                            VALUES (%s, %s, %s, %s, %s, %s)
                            ON CONFLICT (vacancy_id) DO NOTHING
                        """, (
                            vacancy['id'],
                            vacancy['name'],
                            salary_from,
                            salary_to,
                            vacancy['alternate_url'],
                            vacancy['employer']['id']
                        ))
        finally:
            conn.close()

    def get_companies_and_vacancy_count(self, db_name: str) -> List[tuple]:
        """
        Получает список всех компаний и количество вакансий у каждой компании.
        """
        conn = psycopg2.connect(dbname=db_name, **self.params)
        try:
            with conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        SELECT company_name, COUNT(v.vacancy_id) as vacancy_count
                        FROM companies c
                        LEFT JOIN vacancies v ON c.company_id = v.company_id
                        GROUP BY c.company_name
                        ORDER BY vacancy_count DESC;
                    """)
                    return cur.fetchall()
        finally:
            conn.close()

    def get_all_vacancies(self, db_name: str) -> List[tuple]:
        """
        Получает список всех вакансий с указанием названия компании,
        названия вакансии, зарплаты и ссылки на вакансию.
        """
        conn = psycopg2.connect(dbname=db_name, **self.params)
        try:
            with conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        SELECT c.company_name, v.vacancy_name, v.salary_from, v.salary_to, v.vacancy_url
                        FROM vacancies v
                        JOIN companies c ON v.company_id = c.company_id
                        ORDER BY c.company_name, v.vacancy_name;
                    """)
                    return cur.fetchall()
        finally:
            conn.close()

    def get_avg_salary(self, db_name: str) -> float:
        """
        Получает среднюю зарплату по вакансиям (учитывая 'от' и 'до').
        """
        conn = psycopg2.connect(dbname=db_name, **self.params)
        try:
            with conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        SELECT AVG((salary_from + salary_to) / 2)
                        FROM vacancies
                        WHERE salary_from IS NOT NULL AND salary_to IS NOT NULL;
                    """)
                    result = cur.fetchone()
                    return float(result[0]) if result and result[0] is not None else 0.0
        finally:
            conn.close()

    def get_vacancies_with_higher_salary(self, db_name: str) -> List[tuple]:
        """
        Получает список всех вакансий, у которых зарплата выше средней по всем вакансиям.
        """
        avg_salary = self.get_avg_salary(db_name)
        conn = psycopg2.connect(dbname=db_name, **self.params)
        try:
            with conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        SELECT vacancy_name, salary_from, salary_to, vacancy_url
                        FROM vacancies
                        WHERE (salary_from + salary_to) / 2 > %s
                        ORDER BY (salary_from + salary_to) / 2 DESC;
                    """, (avg_salary,))
                    return cur.fetchall()
        finally:
            conn.close()

    def get_vacancies_with_keyword(self, db_name: str, keyword: str) -> List[tuple]:
        """
        Получает список всех вакансий, в названии которых содержатся переданные в метод слова.
        """
        conn = psycopg2.connect(dbname=db_name, **self.params)
        try:
            with conn:
                with conn.cursor() as cur:
                    search_keyword = f"%%{keyword}%%"
                    cur.execute("""
                        SELECT vacancy_name, company_name, salary_from, salary_to, vacancy_url
                        FROM vacancies
                        JOIN companies ON vacancies.company_id = companies.company_id
                        WHERE lower(vacancy_name) LIKE lower(%s)
                        ORDER BY vacancy_name;
                    """, (search_keyword,))
                    return cur.fetchall()
        finally:
            conn.close()