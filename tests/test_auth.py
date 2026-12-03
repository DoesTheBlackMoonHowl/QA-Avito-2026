import pytest
import allure
from utils.helpers import generate_unique_username, generate_password


@allure.feature("Аутентификация")
@allure.story("Регистрация пользователя")
class TestRegistration: 

    @allure.title("Успешная регистрация нового пользователя")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_successful_registration(self, api_client):
        """Успешная регистрация с валидными данными"""
        username = generate_unique_username()
        password = generate_password()

        response = api_client.register(username, password)

        assert response.status_code == 201, f"Ожидался код 201, получен {response.status_code}"

        data = response.json()
        assert "id" in data, "В ответе отсутствует поле 'id'"
        assert "username" in data, "В ответе отсутствует поле 'username'"
        assert isinstance(data["id"], int), "Поле 'id' должно быть числом"
        assert data["username"] == username, f"Username не совпадает: ожидался {username}, получен {data['username']}"

    @allure.title("Регистрация с уже существующим username")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_duplicate_username(self, api_client):
        """Попытка регистрации с существующим username"""
        username = generate_unique_username()
        password = generate_password()

        response1 = api_client.register(username, password)
        assert response1.status_code == 201

        response2 = api_client.register(username, password)
        assert response2.status_code == 409, f"Ожидался код 409 (Conflict), получен {response2.status_code}"

    @allure.title("Регистрация с пустым username")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_empty_username(self, api_client):
        """Регистрация с пустым username"""
        response = api_client.register("", generate_password())
        assert response.status_code == 400, f"Ожидался код 400, получен {response.status_code}"

    @allure.title("Регистрация с пустым password")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_empty_password(self, api_client):
        """Регистрация с пустым password"""
        response = api_client.register(generate_unique_username(), "")
        assert response.status_code == 400, f"Ожидался код 400, получен {response.status_code}"

    @allure.title("Регистрация с очень длинным username")
    @allure.severity(allure.severity_level.MINOR)
    @pytest.mark.negative
    def test_very_long_username(self, api_client):
        """Регистрация с username длиной 1000000 символов"""
        username = "a" * 1000000
        password = generate_password()

        response = api_client.register(username, password)
        assert response.status_code in [400], f"Ожидался код 400, получен {response.status_code}"

    @allure.title("Регистрация с коротким паролем")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_short_password(self, api_client):
        """Регистрация с паролем из 1 символа"""
        response = api_client.register(generate_unique_username(), "1")
        assert response.status_code in [400], f"Ожидался код 400, получен {response.status_code}"


@allure.feature("Аутентификация")
@allure.story("Авторизация пользователя")
class TestAuthorization:

    @allure.title("Успешная авторизация зарегистрированного пользователя")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_successful_authorization(self, api_client, registered_user):
        """Успешная авторизация с корректными данными"""
        response = api_client.authorize(
            registered_user["username"],
            registered_user["password"]
        )

        assert response.status_code == 200, f"Ожидался код 200, получен {response.status_code}"

        data = response.json()
        assert "accessToken" in data, "В ответе отсутствует поле 'accessToken'"
        assert "tokenType" in data, "В ответе отсутствует поле 'tokenType'"
        assert data["tokenType"] == "Bearer", f"Ожидался tokenType 'Bearer', получен {data['tokenType']}"
        assert len(data["accessToken"]) > 0, "accessToken не должен быть пустым"

    @allure.title("Авторизация с неверным паролем")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.negative
    def test_wrong_password(self, api_client, registered_user):
        """Попытка авторизации с неверным паролем"""
        response = api_client.authorize(
            registered_user["username"],
            "WrongPassword123!"
        )

        assert response.status_code == 401, f"Ожидался код 401, получен {response.status_code}"

    @allure.title("Авторизация несуществующего пользователя")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_nonexistent_user(self, api_client):
        """Попытка авторизации несуществующего пользователя"""
        response = api_client.authorize(
            "nonexistent_user_12345",
            generate_password()
        )

        assert response.status_code == 401, f"Ожидался код 401, получен {response.status_code}"

    @allure.title("Авторизация с пустыми credentials")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_empty_credentials(self, api_client):
        """Попытка авторизации с пустыми данными"""
        response = api_client.authorize("", "")
        assert response.status_code in [400, 401], f"Ожидался код 400 или 401, получен {response.status_code}"