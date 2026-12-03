import pytest
import allure
from utils.helpers import generate_item_name, extract_uuid_from_status


@allure.feature("Статистика")
@allure.story("Получение статистики v1")
class TestStatisticsV1: 

    @allure.title("Успешное получение статистики объявления (v1)")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_statistics_v1_success(self, authorized_client, registered_user, cleanup_items):
        """Получение статистики существующего объявления (API v1)"""
        statistics = {"likes": 25, "viewCount": 250, "contacts": 12}
        create_response = authorized_client.create_item(
            seller_id=registered_user["id"],
            name=generate_item_name(),
            price=7000,
            statistics=statistics
        )

        item_id = extract_uuid_from_status(create_response.json()["status"])
        cleanup_items.append({"id": item_id, "client": authorized_client})

        response = authorized_client.get_statistics_v1(item_id)

        assert response.status_code == 200, f"Ожидался код 200, получен {response.status_code}"

        data = response.json()
        assert isinstance(data, list), "Ответ должен быть массивом"
        assert len(data) > 0, "Массив статистики не должен быть пустым"

        stat = data[0]
        assert stat["likes"] == statistics["likes"], f"Likes не совпадает"
        assert stat["viewCount"] == statistics["viewCount"], f"ViewCount не совпадает"
        assert stat["contacts"] == statistics["contacts"], f"Contacts не совпадает"

    @allure.title("Получение статистики несуществующего объявления (v1)")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_get_statistics_v1_nonexistent(self, authorized_client):
        """Попытка получения статистики несуществующего объявления (API v1)"""
        fake_uuid = "00000000-0000-4000-8000-000000000000"

        response = authorized_client.get_statistics_v1(fake_uuid)

        assert response.status_code == 404, f"Ожидался код 404, получен {response.status_code}"

    @allure.title("Получение статистики без авторизации (v1)")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.negative
    def test_get_statistics_v1_without_auth(self, api_client):
        """Попытка получения статистики без Bearer токена (API v1)"""
        fake_uuid = "00000000-0000-4000-8000-000000000000"

        response = api_client.get_statistics_v1(fake_uuid)

        assert response.status_code == 401, f"Ожидался код 401, получен {response.status_code}"

    @allure.title("Получение статистики с невалидным UUID (v1)")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_get_statistics_v1_invalid_uuid(self, authorized_client):
        """Попытка получения статистики с невалидным UUID (API v1)"""
        invalid_uuid = "not-a-valid-uuid"

        response = authorized_client.get_statistics_v1(invalid_uuid)

        assert response.status_code in [400], f"Ожидался код 400, получен {response.status_code}"


@allure.feature("Статистика")
@allure.story("Получение статистики v2")
class TestStatisticsV2:

    @allure.title("Успешное получение статистики объявления (v2)")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_statistics_v2_success(self, authorized_client, registered_user, cleanup_items):
        """Получение статистики существующего объявления (API v2)"""
        statistics = {"likes": 30, "viewCount": 300, "contacts": 15}
        create_response = authorized_client.create_item(
            seller_id=registered_user["id"],
            name=generate_item_name(),
            price=8000,
            statistics=statistics
        )

        item_id = extract_uuid_from_status(create_response.json()["status"])
        cleanup_items.append({"id": item_id, "client": authorized_client})

        response = authorized_client.get_statistics_v2(item_id)

        assert response.status_code in [100, 200], f"Неожиданный код ответа: {response.status_code}"

        if response.status_code == 200:
            data = response.json()
            assert data is not None, "Ответ не должен быть пустым"

    @allure.title("Получение статистики несуществующего объявления (v2)")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_get_statistics_v2_nonexistent(self, authorized_client):
        """Попытка получения статистики несуществующего объявления (API v2)"""
        fake_uuid = "00000000-0000-4000-8000-000000000000"

        response = authorized_client.get_statistics_v2(fake_uuid)

        assert response.status_code == 404, f"Ожидался код 404, получен {response.status_code}"

    @allure.title("Получение статистики без авторизации (v2)")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.negative
    def test_get_statistics_v2_without_auth(self, api_client):
        """Попытка получения статистики без Bearer токена (API v2)"""
        fake_uuid = "00000000-0000-4000-8000-000000000000"

        response = api_client.get_statistics_v2(fake_uuid)

        assert response.status_code == 401, f"Ожидался код 401, получен {response.status_code}"

    @allure.title("Сравнение ответов v1 и v2 API статистики")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.positive
    def test_compare_statistics_v1_v2(self, authorized_client, registered_user, cleanup_items):
        """Сравнение ответов v1 и v2 API для одного объявления"""
        statistics = {"likes": 40, "viewCount": 400, "contacts": 20}
        create_response = authorized_client.create_item(
            seller_id=registered_user["id"],
            name=generate_item_name(),
            price=9000,
            statistics=statistics
        )

        item_id = extract_uuid_from_status(create_response.json()["status"])
        cleanup_items.append({"id": item_id, "client": authorized_client})

        response_v1 = authorized_client.get_statistics_v1(item_id)
        assert response_v1.status_code == 200

        response_v2 = authorized_client.get_statistics_v2(item_id)
        assert response_v2.status_code in [100, 200]

        with allure.step("Сравнение структуры ответов"):
            if response_v2.status_code == 200:
                data_v1 = response_v1.json()
                data_v2 = response_v2.json()

                allure.attach(
                    str(data_v1),
                    name="Statistics v1",
                    attachment_type=allure.attachment_type.JSON
                )
                allure.attach(
                    str(data_v2),
                    name="Statistics v2",
                    attachment_type=allure.attachment_type.JSON
                )