from configparser import ConfigParser
from pathlib import Path

def config(filename: str | Path = 'database.ini', section: str = 'postgresql') -> dict:
    """
    Считывает конфигурацию базы данных из файла .ini.

    :param filename: Имя файла конфигурации.
    :param section: Название секции в .ini файле.
    :return: Словарь с параметрами подключения.
    """
    # Создаем парсер и читаем файл
    parser = ConfigParser()
    
    # Преобразуем имя файла в абсолютный путь относительно этого файла
    # Это делает путь к database.ini независимым от того, откуда запускается скрипт
    if isinstance(filename, str):
        # Предполагаем, что .ini файл лежит в корне проекта, на один уровень выше папки src
        config_path = Path(__file__).parent.parent / filename
    else:
        config_path = filename

    parser.read(config_path)

    # Получаем секцию postgresql
    db = {}
    if parser.has_section(section):
        params = parser.items(section)
        for param in params:
            db[param[0]] = param[1]
    else:
        raise Exception(
            f'Секция {section} не найдена в файле {config_path}')

    return db
