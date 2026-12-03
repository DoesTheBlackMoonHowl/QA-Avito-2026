import requests
import allure
from typing import Optional, Dict, Any


class APIClient:
    """Клиент для работы с API"""
 
    def __init__(self, base_url: str = "https://qa-internship.avito.com"):
        self.base_url = base_url
        self.session = requests.Session()
        self.access_token: Optional[str] = None
        self.seller_id: Optional[int] = None

    def _get_headers(self, auth_required: bool = False) -> Dict[str, str]:
        """Формирует заголовки для запроса"""
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        if auth_required and self.access_token:
            headers["Authorization"] = f"Bearer {self.access_token}"
        return headers

    @allure.step("POST /api/1/register - Регистрация пользователя")
    def register(self, username: str, password: str) -> requests.Response:
        """Регистрация нового пользователя"""
        url = f"{self.base_url}/api/1/register"
        payload = {
            "username": username,
            "password": password
        }

        with allure.step(f"Регистрация пользователя: {username}"):
            response = self.session.post(url, json=payload, headers=self._get_headers())

            allure.attach(
                str(payload),
                name="Request Body",
                attachment_type=allure.attachment_type.JSON
            )
            allure.attach(
                response.text,
                name="Response Body",
                attachment_type=allure.attachment_type.JSON
            )

            if response.status_code == 201:
                self.seller_id = response.json().get("id")

            return response

    @allure.step("POST /api/1/autorize - Авторизация пользователя")
    def authorize(self, username: str, password: str) -> requests.Response:
        """Авторизация пользователя"""
        url = f"{self.base_url}/api/1/autorize"
        payload = {
            "username": username,
            "password": password
        }

        with allure.step(f"Авторизация пользователя: {username}"):
            response = self.session.post(url, json=payload, headers=self._get_headers())

            allure.attach(
                str(payload),
                name="Request Body",
                attachment_type=allure.attachment_type.JSON
            )
            allure.attach(
                response.text,
                name="Response Body",
                attachment_type=allure.attachment_type.JSON
            )

            if response.status_code == 200:
                self.access_token = response.json().get("accessToken")

            return response

    @allure.step("POST /api/1/item - Создание объявления")
    def create_item(self, seller_id: int, name: str, price: int,
                    statistics: Optional[Dict[str, int]] = None) -> requests.Response:
        """Создание объявления"""
        url = f"{self.base_url}/api/1/item"
        payload = {
            "sellerID": seller_id,
            "name": name,
            "price": price,
            "statistics": statistics or {
                "likes": 0,
                "viewCount": 0,
                "contacts": 0
            }
        }

        response = self.session.post(url, json=payload, headers=self._get_headers(auth_required=True))

        allure.attach(
            str(payload),
            name="Request Body",
            attachment_type=allure.attachment_type.JSON
        )
        allure.attach(
            response.text,
            name="Response Body",
            attachment_type=allure.attachment_type.JSON
        )

        return response

    @allure.step("GET /api/1/item/{item_id} - Получение объявления по ID")
    def get_item(self, item_id: str) -> requests.Response:
        """Получение объявления по ID"""
        url = f"{self.base_url}/api/1/item/{item_id}"

        response = self.session.get(url, headers=self._get_headers(auth_required=True))

        allure.attach(
            response.text,
            name="Response Body",
            attachment_type=allure.attachment_type.JSON
        )

        return response

    @allure.step("GET /api/1/{seller_id}/item - Получение объявлений продавца")
    def get_seller_items(self, seller_id: int) -> requests.Response:
        """Получение всех объявлений продавца"""
        url = f"{self.base_url}/api/1/{seller_id}/item"

        response = self.session.get(url, headers=self._get_headers(auth_required=True))

        allure.attach(
            response.text,
            name="Response Body",
            attachment_type=allure.attachment_type.JSON
        )

        return response

    @allure.step("GET /api/1/statistic/{item_id} - Получение статистики v1")
    def get_statistics_v1(self, item_id: str) -> requests.Response:
        """Получение статистики объявления (версия 1)"""
        url = f"{self.base_url}/api/1/statistic/{item_id}"

        response = self.session.get(url, headers=self._get_headers(auth_required=True))

        allure.attach(
            response.text,
            name="Response Body",
            attachment_type=allure.attachment_type.JSON
        )

        return response

    @allure.step("GET /api/2/statistic/{item_id} - Получение статистики v2")
    def get_statistics_v2(self, item_id: str) -> requests.Response:
        """Получение статистики объявления (версия 2)"""
        url = f"{self.base_url}/api/2/statistic/{item_id}"

        response = self.session.get(url, headers=self._get_headers(auth_required=True))

        allure.attach(
            response.text,
            name="Response Body",
            attachment_type=allure.attachment_type.JSON
        )

        return response

    @allure.step("DELETE /api/2/item/{item_id} - Удаление объявления")
    def delete_item(self, item_id: str) -> requests.Response:
        """Удаление объявления"""
        url = f"{self.base_url}/api/2/item/{item_id}"

        response = self.session.delete(url, headers=self._get_headers(auth_required=True))

        allure.attach(
            response.text,
            name="Response Body",
            attachment_type=allure.attachment_type.JSON
        )

        return response