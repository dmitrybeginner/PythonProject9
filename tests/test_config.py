
import pytest
from config import config

def test_config_success(tmp_path):
    """Тестирует успешное считывание конфигурации."""
    # Создаем временный файл database.ini
    config_file = tmp_path / "database.ini"
    config_content = """
[postgresql]
_host=localhost
_user=postgres
_password=secret
_port=5432
"""
    config_file.write_text(config_content)

    # Вызываем функцию config
    params = config(filename=config_file)

    # Проверяем результат
    assert params == {
        '_host': 'localhost',
        '_user': 'postgres',
        '_password': 'secret',
        '_port': '5432'
    }

def test_config_section_not_found(tmp_path):
    """Тестирует выбрасывание исключения, если секция не найдена."""
    # Создаем временный файл без нужной секции
    config_file = tmp_path / "database.ini"
    config_content = """
[other_section]
_key=value
"""
    config_file.write_text(config_content)

    # Проверяем, что выбрасывается исключение
    with pytest.raises(Exception, match=r"Секция postgresql не найдена в файле"):
        config(filename=config_file)
