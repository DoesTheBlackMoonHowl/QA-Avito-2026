import pytest
import allure
from utils.api_client import APIClient
from utils.helpers import generate_unique_username, generate_password


@pytest.fixture(scope="session")
def base_url(): 
    """Базовый URL сервиса"""
    return "https://qa-internship.avito.com"


@pytest.fixture(scope="function")
def api_client(base_url):
    """Создает экземпляр API клиента"""
    return APIClient(base_url)


@pytest.fixture(scope="function")
def registered_user(api_client):
    """Создает и регистрирует нового пользователя"""
    username = generate_unique_username()
    password = generate_password()

    with allure.step(f"Регистрация тестового пользователя: {username}"):
        response = api_client.register(username, password)
        assert response.status_code == 201, f"Не удалось зарегистрировать пользователя: {response.text}"

        user_data = response.json()

    return {
        "username": username,
        "password": password,
        "id": user_data["id"]
    }


@pytest.fixture(scope="function")
def authorized_client(api_client, registered_user):
    """Создает авторизованного клиента"""
    with allure.step(f"Авторизация пользователя: {registered_user['username']}"):
        response = api_client.authorize(
            registered_user["username"],
            registered_user["password"]
        )
        assert response.status_code == 200, f"Не удалось авторизовать пользователя: {response.text}"

    return api_client


@pytest.fixture(scope="function")
def cleanup_items():
    """Очистка созданных объявлений после теста"""
    items_to_delete = []

    yield items_to_delete

    # Cleanup
    if items_to_delete:
        client = items_to_delete[0].get("client")
        for item in items_to_delete:
            item_id = item.get("id")
            if item_id and client:
                try:
                    with allure.step(f"Удаление объявления {item_id}"):
                        client.delete_item(item_id)
                except Exception as e:
                    allure.attach(
                        str(e),
                        name="Cleanup Error",
                        attachment_type=allure.attachment_type.TEXT
                    )