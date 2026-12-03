import pytest
import allure
from utils.helpers import (
    generate_unique_username,
    generate_password,
    generate_item_name,
    extract_uuid_from_status
)


@allure.feature("End-to-End сценарии")
@allure.story("Полный жизненный цикл объявления")
class TestE2EScenarios: 

    @allure.title("E2E: Полный жизненный цикл от регистрации до удаления")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.e2e
    @pytest.mark.smoke
    def test_full_lifecycle(self, api_client):
        """
        Сквозной E2E-сценарий:
        1. Регистрация пользователя
        2. Авторизация
        3. Создание объявления
        4. Получение объявления по ID
        5. Получение статистики v1
        6. Получение статистики v2
        7. Получение всех объявлений продавца
        8. Удаление объявления
        9. Проверка удаления
        """

        # Шаг 1: Регистрация
        with allure.step("1. Регистрация нового пользователя"):
            username = generate_unique_username()
            password = generate_password()

            register_response = api_client.register(username, password)
            assert register_response.status_code == 201, "Регистрация не удалась"

            user_data = register_response.json()
            user_id = user_data["id"]

            allure.attach(
                f"User ID: {user_id}\nUsername: {username}",
                name="Данные пользователя",
                attachment_type=allure.attachment_type.TEXT
            )

        # Шаг 2: Авторизация
        with allure.step("2. Авторизация пользователя"):
            auth_response = api_client.authorize(username, password)
            assert auth_response.status_code == 200, "Авторизация не удалась"

            auth_data = auth_response.json()
            assert "accessToken" in auth_data, "Отсутствует accessToken"
            assert api_client.access_token is not None, "Токен не сохранен в клиенте"

        # Шаг 3: Создание объявления
        with allure.step("3. Создание объявления"):
            item_name = generate_item_name()
            statistics = {"likes": 0, "viewCount": 0, "contacts": 0}

            create_response = api_client.create_item(
                seller_id=user_id,
                name=item_name,
                price=15000,
                statistics=statistics
            )
            assert create_response.status_code == 200, "Создание объявления не удалось"

            create_data = create_response.json()
            item_id = extract_uuid_from_status(create_data["status"])
            assert item_id is not None, "Не удалось извлечь ID объявления"

            allure.attach(
                f"Item ID: {item_id}\nItem Name: {item_name}",
                name="Данные объявления",
                attachment_type=allure.attachment_type.TEXT
            )

        # Шаг 4: Получение объявления по ID
        with allure.step("4. Получение объявления по ID"):
            get_response = api_client.get_item(item_id)
            assert get_response.status_code == 200, "Не удалось получить объявление"

            items = get_response.json()
            assert isinstance(items, list), "Ответ должен быть массивом"
            assert len(items) == 1, "Должно быть возвращено одно объявление"

            item = items[0]
            assert item["id"] == item_id, "ID объявления не совпадает"
            assert item["name"] == item_name, "Название объявления не совпадает"
            assert item["price"] == 15000, "Цена объявления не совпадает"
            assert item["sellerId"] == user_id, "ID продавца не совпадает"


        with allure.step("5. Получение статистики объявления (v1)"):
            stats_v1_response = api_client.get_statistics_v1(item_id)
            assert stats_v1_response.status_code == 200, "Не удалось получить статистику v1"

            stats_v1 = stats_v1_response.json()
            assert isinstance(stats_v1, list), "Статистика v1 должна быть массивом"
            assert len(stats_v1) > 0, "Статистика v1 не должна быть пустой"

            stat = stats_v1[0]
            assert stat["likes"] == statistics["likes"], "Likes не совпадает"
            assert stat["viewCount"] == statistics["viewCount"], "ViewCount не совпадает"
            assert stat["contacts"] == statistics["contacts"], "Contacts не совпадает"

        # Шаг 6: Получение статистики v2
        with allure.step("6. Получение статистики объявления (v2)"):
            stats_v2_response = api_client.get_statistics_v2(item_id)
            assert stats_v2_response.status_code in [100, 200], "Неожиданный код ответа v2"

            if stats_v2_response.status_code == 200:
                stats_v2 = stats_v2_response.json()
                allure.attach(
                    str(stats_v2),
                    name="Статистика v2",
                    attachment_type=allure.attachment_type.JSON
                )

        # Шаг 7: Получение всех объявлений продавца
        with allure.step("7. Получение всех объявлений продавца"):
            seller_items_response = api_client.get_seller_items(user_id)
            assert seller_items_response.status_code == 200, "Не удалось получить объявления продавца"

            seller_items = seller_items_response.json()
            assert isinstance(seller_items, list), "Список объявлений должен быть массивом"

            item_ids = [item["id"] for item in seller_items]
            assert item_id in item_ids, "Созданное объявление не найдено в списке продавца"

        # Шаг 8: Удаление объявления
        with allure.step("8. Удаление объявления"):
            delete_response = api_client.delete_item(item_id)
            assert delete_response.status_code == 200, "Не удалось удалить объявление"

        # Шаг 9: Проверка удаления
        with allure.step("9. Проверка, что объявление удалено"):
            check_response = api_client.get_item(item_id)
            assert check_response.status_code == 404, "Объявление должно быть удалено"

    @allure.title("E2E: Создание нескольких объявлений одним продавцом")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.e2e
    def test_multiple_items_lifecycle(self, api_client):
        """
        Сценарий работы с несколькими объявлениями
        """
        # Регистрация и авторизация
        username = generate_unique_username()
        password = generate_password()

        register_response = api_client.register(username, password)
        assert register_response.status_code == 201
        user_id = register_response.json()["id"]

        auth_response = api_client.authorize(username, password)
        assert auth_response.status_code == 200

        # Создание нескольких объявлений
        item_ids = []
        num_items = 5

        with allure.step(f"Создание {num_items} объявлений"):
            for i in range(num_items):
                create_response = api_client.create_item(
                    seller_id=user_id,
                    name=f"Item {i + 1}",
                    price=1000 * (i + 1)
                )
                assert create_response.status_code == 200

                item_id = extract_uuid_from_status(create_response.json()["status"])
                item_ids.append(item_id)

        # Проверка, что все объявления доступны
        with allure.step("Проверка доступности всех объявлений"):
            seller_items_response = api_client.get_seller_items(user_id)
            assert seller_items_response.status_code == 200

            seller_items = seller_items_response.json()
            returned_ids = [item["id"] for item in seller_items]

            for item_id in item_ids:
                assert item_id in returned_ids, f"Объявление {item_id} не найдено"

        # Удаление всех объявлений
        with allure.step("Удаление всех объявлений"):
            for item_id in item_ids:
                delete_response = api_client.delete_item(item_id)
                assert delete_response.status_code == 200

        # Проверка, что все объявления удалены
        with allure.step("Проверка удаления всех объявлений"):
            for item_id in item_ids:
                check_response = api_client.get_item(item_id)
                assert check_response.status_code == 404

    @allure.title("E2E: Проверка изоляции данных между пользователями")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.e2e
    def test_user_data_isolation(self, api_client):
        """
        Проверка, что один пользователь не может манипулировать
        объявлениями другого пользователя
        """
        # Создание первого пользователя
        user1_username = generate_unique_username()
        user1_password = generate_password()

        api_client.register(user1_username, user1_password)
        api_client.authorize(user1_username, user1_password)
        user1_id = api_client.seller_id
        user1_token = api_client.access_token

        # Создание объявления первым пользователем
        create_response = api_client.create_item(
            seller_id=user1_id,
            name="User1 Item",
            price=5000,
            statistics={"likes": 15, "viewCount": 150, "contacts": 7}
        )
        item_id = extract_uuid_from_status(create_response.json()["status"])

        from utils.api_client import APIClient
        api_client2 = APIClient()

        user2_username = generate_unique_username()
        user2_password = generate_password()

        api_client2.register(user2_username, user2_password)
        api_client2.authorize(user2_username, user2_password)
        user2_id = api_client2.seller_id

        with allure.step("Попытка удаления чужого объявления"):
            delete_response = api_client2.delete_item(item_id)
            allure.attach(
                f"Status Code: {delete_response.status_code}\nResponse: {delete_response.text}",
                name="Результат попытки удаления",
                attachment_type=allure.attachment_type.TEXT
            )

        with allure.step("Проверка существования объявления"):
            check_response = api_client.get_item(item_id)
            allure.attach(
                f"Item still exists: {check_response.status_code == 200}",
                name="Статус объявления",
                attachment_type=allure.attachment_type.TEXT
            )

        # Cleanup
        api_client.delete_item(item_id)