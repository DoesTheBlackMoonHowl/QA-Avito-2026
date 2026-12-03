import time
import pytest
import allure
from utils.helpers import generate_item_name, extract_uuid_from_status, validate_uuid, generate_number


@allure.feature("Объявления")
@allure.story("Создание объявления")
class TestItemCreation: 

    @allure.title("Успешное создание объявления")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_create_item_success(self, authorized_client, registered_user, cleanup_items):
        """Создание объявления с валидными данными"""
        item_name = generate_item_name()

        response = authorized_client.create_item(
            seller_id=registered_user["id"],
            name=item_name,
            price=generate_number(),
            statistics={"likes": 10, "viewCount": 100, "contacts": 5}
        )

        assert response.status_code == 200, f"Ожидался код 200, получен {response.status_code}"

        data = response.json()
        assert "status" in data, "В ответе отсутствует поле 'status'"

        item_id = extract_uuid_from_status(data["status"])
        assert item_id is not None, "Не удалось извлечь UUID из ответа"
        assert validate_uuid(item_id), f"Некорректный формат UUID: {item_id}"

        cleanup_items.append({"id": item_id, "client": authorized_client})

    @allure.title("Создание объявления без авторизации")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.negative
    def test_create_item_without_auth(self, api_client, registered_user):
        """Попытка создания объявления без Bearer токена"""
        response = api_client.create_item(
            seller_id=registered_user["id"],
            name=generate_item_name(),
            price=generate_number()
        )

        assert response.status_code == 401, f"Ожидался код 401, получен {response.status_code}"

    @allure.title("Создание объявления с чужим sellerID")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.negative
    def test_create_item_wrong_seller_id(self, authorized_client, registered_user):
        """Попытка создания объявления с sellerID другого пользователя"""
        wrong_seller_id = registered_user["id"] - 1

        response = authorized_client.create_item(
            seller_id=wrong_seller_id,
            name=generate_item_name(),
            price=generate_number()
        )

        assert response.status_code in [400], f"Ожидался код 400, получен {response.status_code}"

    @allure.title("Создание объявления с отрицательной ценой")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_create_item_negative_price(self, authorized_client, registered_user):
        """Создание объявления с отрицательной ценой"""
        response = authorized_client.create_item(
            seller_id=registered_user["id"],
            name=generate_item_name(),
            price=generate_number() * -1
        )

        assert response.status_code in [400], f"Ожидался код 400, получен {response.status_code}"

    @allure.title("Создание объявления с нулевой ценой")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.positive
    def test_create_item_zero_price(self, authorized_client, registered_user, cleanup_items):
        """Создание объявления с ценой 0"""
        response = authorized_client.create_item(
            seller_id=registered_user["id"],
            name=generate_item_name(),
            price=0
        )

        assert response.status_code == 400, f"Ожидался код 400, получен {response.status_code}"

        if response.status_code == 200:
            data = response.json()
            item_id = extract_uuid_from_status(data["status"])
            if item_id:
                cleanup_items.append({"id": item_id, "client": authorized_client})

    @allure.title("Создание объявления с максимальной ценой")
    @allure.severity(allure.severity_level.MINOR)
    @pytest.mark.positive
    def test_create_item_max_price(self, authorized_client, registered_user, cleanup_items):
        """Создание объявления с очень большой ценой"""
        response = authorized_client.create_item(
            seller_id=registered_user["id"],
            name=generate_item_name(),
            price=2147483647
        )

        assert response.status_code in [200], f"Ожидался код 200, получен {response.status_code}"

        if response.status_code == 200:
            data = response.json()
            item_id = extract_uuid_from_status(data["status"])
            if item_id:
                cleanup_items.append({"id": item_id, "client": authorized_client})

    @allure.title("Создание объявления с пустым названием")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_create_item_empty_name(self, authorized_client, registered_user):
        """Создание объявления с пустым названием"""
        response = authorized_client.create_item(
            seller_id=registered_user["id"],
            name="",
            price=1000
        )

        assert response.status_code in [400], f"Ожидался код 400, получен {response.status_code}"

    @allure.title("Создание объявления с отрицательной статистикой")
    @allure.severity(allure.severity_level.MINOR)
    @pytest.mark.negative
    def test_create_item_negative_statistics(self, authorized_client, registered_user):
        """Создание объявления с отрицательными значениями статистики"""
        response = authorized_client.create_item(
            seller_id=registered_user["id"],
            name=generate_item_name(),
            price=1000,
            statistics={"likes": -1, "viewCount": -10, "contacts": -5}
        )

        assert response.status_code in [400], f"Ожидался код 400, получен {response.status_code}"

    @allure.title("Создание объявления без статистики")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_create_item_null_statistics(self, authorized_client, registered_user):
        """Создание объявления без статистики"""
        response = authorized_client.create_item(
            seller_id=registered_user["id"],
            name=generate_item_name(),
            price=1000,
            statistics={"likes": 0, "viewCount": 0, "contacts": 0}
        )

        assert response.status_code in [200], f"Ожидался код 200, получен {response.status_code}"

@allure.feature("Объявления")
@allure.story("Получение объявления")
class TestItemRetrieval:

    @allure.title("Успешное получение объявления по ID")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_item_by_id_success(self, authorized_client, registered_user, cleanup_items):
        """Получение существующего объявления по ID"""
        item_name = generate_item_name()
        create_response = authorized_client.create_item(
            seller_id=registered_user["id"],
            name=item_name,
            price=5000,
            statistics={"likes": 15, "viewCount": 150, "contacts": 7}
        )

        item_id = extract_uuid_from_status(create_response.json()["status"])
        cleanup_items.append({"id": item_id, "client": authorized_client})

        response = authorized_client.get_item(item_id)

        assert response.status_code == 200, f"Ожидался код 200, получен {response.status_code}"

        data = response.json()
        assert isinstance(data, list), "Ответ должен быть массивом"
        assert len(data) == 1, f"Ожидался массив из 1 элемента, получено {len(data)}"

        item = data[0]
        assert item["id"] == item_id, f"ID не совпадает: ожидался {item_id}, получен {item['id']}"
        assert item["name"] == item_name, f"Название не совпадает"
        assert item["price"] == 5000, f"Цена не совпадает"
        assert item["sellerId"] == registered_user["id"], f"sellerId не совпадает"

    @allure.title("Получение несуществующего объявления")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_get_nonexistent_item(self, authorized_client):
        """Попытка получения объявления с несуществующим UUID"""
        fake_uuid = "00000000-0000-4000-8000-000000000000"

        response = authorized_client.get_item(fake_uuid)

        assert response.status_code == 404, f"Ожидался код 404, получен {response.status_code}"

    @allure.title("Получение объявления с невалидным UUID")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_get_item_invalid_uuid(self, authorized_client):
        """Попытка получения объявления с невалидным UUID"""
        invalid_uuid = "invalid-uuid-format"

        response = authorized_client.get_item(invalid_uuid)

        assert response.status_code in [400], f"Ожидался код 400, получен {response.status_code}"

    @allure.title("Получение объявления без авторизации")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.negative
    def test_get_item_without_auth(self, api_client):
        """Попытка получения объявления без Bearer токена"""
        fake_uuid = "00000000-0000-4000-8000-000000000000"

        response = api_client.get_item(fake_uuid)

        assert response.status_code == 401, f"Ожидался код 401, получен {response.status_code}"


@allure.feature("Объявления")
@allure.story("Получение объявлений продавца")
class TestSellerItems:

    @allure.title("Получение всех объявлений продавца")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_get_seller_items_success(self, authorized_client, registered_user, cleanup_items):
        """Получение списка объявлений конкретного продавца"""
        created_items = []
        for i in range(3):
            create_response = authorized_client.create_item(
                seller_id=registered_user["id"],
                name=f"Item {i}",
                price=1000 * (i + 1),
                statistics={"likes": 1, "viewCount": 1, "contacts": 1}
            )
            assert create_response.status_code == 200, f"Не удалось создать объявление: {create_response.status_code}"

            item_id = extract_uuid_from_status(create_response.json()["status"])
            created_items.append(item_id)
            cleanup_items.append({"id": item_id, "client": authorized_client})
        time.sleep(0.5)
        response = authorized_client.get_seller_items(registered_user["id"])

        assert response.status_code == 200, f"Ожидался код 200, получен {response.status_code}"

        data = response.json()
        assert isinstance(data, list), "Ответ должен быть массивом"
        assert len(data) >= 3, f"Ожидалось минимум 3 объявления, получено {len(data)}"

        returned_ids = [item["id"] for item in data]
        for created_id in created_items:
            assert created_id in returned_ids, f"Объявление {created_id} не найдено в списке"

    @allure.title("Получение объявлений продавца без объявлений")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.positive
    def test_get_seller_items_empty(self, authorized_client, registered_user):
        """Получение объявлений продавца, у которого нет объявлений"""
        response = authorized_client.get_seller_items(registered_user["id"])

        assert response.status_code == 200, f"Ожидался код 200, получен {response.status_code}"

        data = response.json()
        assert isinstance(data, list), "Ответ должен быть массивом"

    @allure.title("Получение объявлений несуществующего продавца")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_get_nonexistent_seller_items(self, authorized_client):
        """Попытка получения объявлений несуществующего продавца"""
        fake_seller_id = 999999999

        response = authorized_client.get_seller_items(fake_seller_id)

        assert response.status_code in [200], f"Ожидался код 200, получен {response.status_code}"


@allure.feature("Объявления")
@allure.story("Удаление объявления")
class TestItemDeletion:

    @allure.title("Успешное удаление объявления")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    @pytest.mark.positive
    def test_delete_item_success(self, authorized_client, registered_user):
        """Удаление существующего объявления"""
        create_response = authorized_client.create_item(
            seller_id=registered_user["id"],
            name=generate_item_name(),
            price=3000,
            statistics={"likes": 15, "viewCount": 150, "contacts": 7}
        )

        item_id = extract_uuid_from_status(create_response.json()["status"])

        delete_response = authorized_client.delete_item(item_id)

        assert delete_response.status_code == 200, f"Ожидался код 200, получен {delete_response.status_code}"

        get_response = authorized_client.get_item(item_id)
        assert get_response.status_code == 404, "Объявление должно быть удалено"

    @allure.title("Удаление несуществующего объявления")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_delete_nonexistent_item(self, authorized_client):
        """Попытка удаления несуществующего объявления"""
        fake_uuid = "00000000-0000-4000-8000-000000000000"

        response = authorized_client.delete_item(fake_uuid)

        assert response.status_code == 404, f"Ожидался код 404, получен {response.status_code}"

    @allure.title("Удаление объявления без авторизации")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.negative
    def test_delete_item_without_auth(self, api_client):
        """Попытка удаления объявления без Bearer токена"""
        fake_uuid = "00000000-0000-4000-8000-000000000000"

        response = api_client.delete_item(fake_uuid)

        assert response.status_code == 401, f"Ожидался код 401, получен {response.status_code}"

    @allure.title("Повторное удаление объявления")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.negative
    def test_delete_item_twice(self, authorized_client, registered_user):
        """Повторное удаление уже удаленного объявления"""
        create_response = authorized_client.create_item(
            seller_id=registered_user["id"],
            name=generate_item_name(),
            price=2000,
            statistics={"likes": 15, "viewCount": 150, "contacts": 7}
        )

        item_id = extract_uuid_from_status(create_response.json()["status"])

        first_delete = authorized_client.delete_item(item_id)
        assert first_delete.status_code == 200

        second_delete = authorized_client.delete_item(item_id)
        assert second_delete.status_code == 404, f"Ожидался код 404, получен {second_delete.status_code}"
        
