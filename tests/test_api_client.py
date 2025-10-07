
import pytest
import requests
from api_client import HHApiClient

@pytest.fixture
def client():
    """Фикстура для создания экземпляра HHApiClient."""
    return HHApiClient()

@pytest.fixture
def sample_employer_data():
    """Фикстура с примером данных о работодателе."""
    return {'id': '1740', 'name': 'Яндекс', 'url': 'https://api.hh.ru/employers/1740'}

@pytest.fixture
def sample_vacancies_page1():
    """Фикстура с примером первой страницы вакансий."""
    return {
        'items': [
            {'id': '1', 'name': 'Python Developer'},
            {'id': '2', 'name': 'Data Scientist'}
        ],
        'page': 0,
        'pages': 2
    }

@pytest.fixture
def sample_vacancies_page2():
    """Фикстура с примером второй страницы вакансий."""
    return {
        'items': [
            {'id': '3', 'name': 'DevOps Engineer'}
        ],
        'page': 1,
        'pages': 2
    }

def test_get_employers_success(client, requests_mock, sample_employer_data):
    """Тестирует успешное получение информации о работодателях."""
    employer_id = '1740'
    requests_mock.get(f'https://api.hh.ru/employers/{employer_id}', json=sample_employer_data)
    
    result = client.get_employers([employer_id])
    
    assert len(result) == 1
    assert result[0] == sample_employer_data

def test_get_employers_error(client, requests_mock):
    """Тестирует обработку ошибки при запросе информации о работодателе."""
    employer_id = 'invalid_id'
    requests_mock.get(f'https://api.hh.ru/employers/{employer_id}', status_code=404)
    
    result = client.get_employers([employer_id])
    
    assert result == []

def test_get_vacancies_success_pagination(client, requests_mock, sample_vacancies_page1, sample_vacancies_page2):
    """Тестирует успешное получение вакансий с учетом пагинации."""
    employer_ids = ['1740']
    params = {
        'employer_id': employer_ids,
        'per_page': 100,
        'page': 0
    }
    requests_mock.get('https://api.hh.ru/vacancies', [
        {'json': sample_vacancies_page1, 'status_code': 200},
        {'json': sample_vacancies_page2, 'status_code': 200}
    ])

    result = client.get_vacancies(employer_ids)
    
    assert len(result) == 3
    assert result[0]['id'] == '1'
    assert result[2]['id'] == '3'

def test_get_vacancies_error(client, requests_mock):
    """Тестирует обработку ошибки при запросе списка вакансий."""
    employer_ids = ['1740']
    requests_mock.get('https://api.hh.ru/vacancies', status_code=500)
    
    result = client.get_vacancies(employer_ids)
    
    assert result == []
