import pytest
from unittest.mock import patch, MagicMock, ANY
from db_manager import DBManager

@pytest.fixture
def db_manager():
    """Фикстура для создания экземпляра DBManager с пустыми параметрами."""
    return DBManager(params={})

@patch('psycopg2.connect')
def test_create_database(mock_connect, db_manager):
    """Тестирует создание базы данных."""
    mock_conn = MagicMock()
    mock_cur = MagicMock()
    mock_connect.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cur

    db_name = 'test_db'
    db_manager.create_database(db_name)

    mock_connect.assert_called_with(dbname='postgres', **db_manager.params)
    assert mock_cur.execute.call_count == 2
    mock_cur.execute.assert_any_call(f"DROP DATABASE IF EXISTS {db_name}")
    mock_cur.execute.assert_any_call(f"CREATE DATABASE {db_name}")

@patch('psycopg2.connect')
def test_create_tables(mock_connect, db_manager):
    """Тестирует создание таблиц."""
    mock_cur = MagicMock()
    mock_conn = mock_connect.return_value
    mock_conn.cursor.return_value.__enter__.return_value = mock_cur

    db_name = 'test_db'
    db_manager.create_tables(db_name)

    mock_connect.assert_called_with(dbname=db_name, **db_manager.params)
    assert mock_cur.execute.call_count == 2
    mock_cur.execute.assert_any_call("""
                        CREATE TABLE companies (
                            company_id INT PRIMARY KEY,
                            company_name VARCHAR(255) NOT NULL,
                            company_url TEXT
                        )
                    """)
    mock_cur.execute.assert_any_call("""
                        CREATE TABLE vacancies (
                            vacancy_id INT PRIMARY KEY,
                            vacancy_name VARCHAR(255) NOT NULL,
                            salary_from INT,
                            salary_to INT,
                            vacancy_url TEXT NOT NULL,
                            company_id INT REFERENCES companies(company_id) NOT NULL
                        )
                    """)

@patch('psycopg2.connect')
def test_get_companies_and_vacancy_count(mock_connect, db_manager):
    """Тестирует получение компаний и количества вакансий."""
    mock_cur = MagicMock()
    mock_conn = mock_connect.return_value
    mock_conn.cursor.return_value.__enter__.return_value = mock_cur
    
    expected_data = [('Яндекс', 10), ('VK', 5)]
    mock_cur.fetchall.return_value = expected_data

    result = db_manager.get_companies_and_vacancy_count('test_db')

    assert mock_cur.execute.called
    assert result == expected_data

@patch('psycopg2.connect')
def test_get_all_vacancies(mock_connect, db_manager):
    """Тестирует получение всех вакансий."""
    mock_cur = MagicMock()
    mock_conn = mock_connect.return_value
    mock_conn.cursor.return_value.__enter__.return_value = mock_cur

    expected_data = [('Яндекс', 'Python Dev', 100, 200, 'url')]
    mock_cur.fetchall.return_value = expected_data

    result = db_manager.get_all_vacancies('test_db')

    assert mock_cur.execute.called
    assert result == expected_data

@patch('psycopg2.connect')
def test_get_avg_salary(mock_connect, db_manager):
    """Тестирует получение средней зарплаты."""
    mock_cur = MagicMock()
    mock_conn = mock_connect.return_value
    mock_conn.cursor.return_value.__enter__.return_value = mock_cur

    mock_cur.fetchone.return_value = (150000.0,)

    result = db_manager.get_avg_salary('test_db')

    assert mock_cur.execute.called
    assert result == 150000.0

@patch.object(DBManager, 'get_avg_salary', return_value=150000.0)
@patch('psycopg2.connect')
def test_get_vacancies_with_higher_salary(mock_connect, mock_get_avg, db_manager):
    """Тестирует получение вакансий с зарплатой выше средней."""
    mock_cur = MagicMock()
    mock_conn = mock_connect.return_value
    mock_conn.cursor.return_value.__enter__.return_value = mock_cur

    expected_data = [('Senior Python Dev', 200000, 300000, 'url')]
    mock_cur.fetchall.return_value = expected_data

    result = db_manager.get_vacancies_with_higher_salary('test_db')

    assert mock_get_avg.called
    assert mock_cur.execute.called
    assert result == expected_data

@patch('psycopg2.connect')
def test_get_vacancies_with_keyword(mock_connect, db_manager):
    """Тестирует получение вакансий по ключевому слову."""
    mock_cur = MagicMock()
    mock_conn = mock_connect.return_value
    mock_conn.cursor.return_value.__enter__.return_value = mock_cur

    expected_data = [('Python-разработчик', 'Яндекс', 100, 200, 'url')]
    mock_cur.fetchall.return_value = expected_data

    result = db_manager.get_vacancies_with_keyword('test_db', 'python')

    assert mock_cur.execute.called
    assert result == expected_data
    # Проверяем, что LIKE используется правильно
    mock_cur.execute.assert_called_with(ANY, ('%%python%%',))