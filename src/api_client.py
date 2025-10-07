import requests
from typing import List, Dict, Any

class HHApiClient:
    """
    Класс для работы с API HeadHunter.
    """
    BASE_URL = "https://api.hh.ru"

    def __init__(self):
        """
        Инициализирует клиент.
        """
        pass

    def get_employers(self, employer_ids: List[str]) -> List[Dict[str, Any]]:
        """
        Получает информацию о работодателях по их ID.

        :param employer_ids: Список ID работодателей.
        :return: Список словарей с информацией о работодателях.
        """
        employers_data = []
        for employer_id in employer_ids:
            url = f"{self.BASE_URL}/employers/{employer_id}"
            response = requests.get(url)
            if response.status_code == 200:
                employers_data.append(response.json())
            else:
                print(f"Ошибка при запросе к API для работодателя {employer_id}: {response.status_code}")
        return employers_data

    def get_vacancies(self, employer_ids: List[str]) -> List[Dict[str, Any]]:
        """
        Получает список вакансий для указанных работодателей.

        :param employer_ids: Список ID работодателей.
        :return: Список словарей с информацией о вакансиях.
        """
        vacancies_data = []
        params = {
            'employer_id': employer_ids,
            'per_page': 100,  # Максимальное количество вакансий на странице
            'page': 0
        }

        while True:
            response = requests.get(f"{self.BASE_URL}/vacancies", params=params)
            if response.status_code != 200:
                print(f"Ошибка при запросе к API вакансий: {response.status_code}")
                break

            data = response.json()
            vacancies_data.extend(data.get('items', []))

            if data['page'] >= data['pages'] - 1:
                break
            
            params['page'] += 1

        return vacancies_data