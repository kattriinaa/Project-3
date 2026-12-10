"""API-тести ресурсу /posts (JSONPlaceholder).

Згенеровано командою /gen-test "API: CRUD для /posts, позитивні
й негативні сценарії" з урахуванням правил .claude/rules/api-requests.md.
"""
import allure
import pytest

REQUIRED_FIELDS = {"userId", "id", "title", "body"}


@allure.epic("TechStore API")
@allure.feature("Пости (/posts)")
class TestPostsApi:

    @allure.story("Читання")
    @allure.title("GET /posts повертає 100 постів з обов'язковими полями")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.api
    @pytest.mark.smoke
    def test_get_all_posts(self, api):
        response = api.get("/posts")
        assert response.status_code == 200
        posts = response.json()
        assert len(posts) == 100
        assert all(REQUIRED_FIELDS <= post.keys() for post in posts)

    @allure.story("Читання")
    @allure.title("GET /posts/{post_id} повертає пост з тим самим id")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.api
    @pytest.mark.parametrize("post_id", [1, 50, 100])  # мін., середнє, макс.
    def test_get_post_by_id(self, api, post_id):
        response = api.get(f"/posts/{post_id}")
        assert response.status_code == 200
        assert response.json()["id"] == post_id

    @allure.story("Читання")
    @allure.title("GET /posts/{post_id} для неіснуючого id повертає 404")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.api
    @pytest.mark.parametrize("post_id", [0, 101, 99999])  # за межами 1–100
    def test_get_nonexistent_post_returns_404(self, api, post_id):
        response = api.get(f"/posts/{post_id}")
        assert response.status_code == 404
        assert response.json() == {}

    @allure.story("Створення")
    @allure.title("POST /posts створює пост і повертає 201")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.api
    def test_create_post(self, api, new_post):
        response = api.post("/posts", json=new_post)
        assert response.status_code == 201
        body = response.json()
        assert body["title"] == new_post["title"]
        assert body["body"] == new_post["body"]
        assert isinstance(body["id"], int)

    @allure.story("Оновлення")
    @allure.title("PUT /posts/1 оновлює заголовок")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.api
    def test_update_post(self, api, new_post):
        response = api.put("/posts/1", json={**new_post, "id": 1})
        assert response.status_code == 200
        assert response.json()["title"] == new_post["title"]

    @allure.story("Видалення")
    @allure.title("DELETE /posts/1 повертає 200")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.api
    def test_delete_post(self, api):
        response = api.delete("/posts/1")
        assert response.status_code == 200

    @allure.story("Фільтрація")
    @allure.title("GET /posts?userId=1 повертає лише пости користувача 1")
    @allure.severity(allure.severity_level.MINOR)
    @pytest.mark.api
    def test_filter_posts_by_user(self, api):
        response = api.get("/posts", params={"userId": 1})
        assert response.status_code == 200
        posts = response.json()
        assert posts, "Список постів порожній"
        assert {post["userId"] for post in posts} == {1}
