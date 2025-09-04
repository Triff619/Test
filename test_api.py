import pytest
from typing import Generator
import requests
from typing import Dict,Any

class TestPosts():

    BASE_URL = "https://jsonplaceholder.typicode.com/posts"


    @pytest.fixture(scope = "class")
    def session(self) -> Generator[requests.Session,None,None]:
        session = requests.Session()
        yield session
        session.close()

    def test_get_all_posts_status_code(self, session: requests.Session) -> None:
        response = session.get(self.BASE_URL)
        assert response.status_code == 200, f"Received {response.status_code}"

    def test_get_all_posts_structure(self,session:requests.Session) -> None:
        response = session.get(self.BASE_URL)
        posts = response.json()

        assert isinstance(posts,list) 

        assert len(posts) > 0

        required_fields = {"userId","id","title","body"}
        for post in posts[:3]:
            assert all(field in post for field in required_fields),(f"missing fields{post}")

    @pytest.mark.parametrize("post_id", [1, 5, 10, 50, 100])
    def test_get_specific_post_status_code(self, session: requests.Session, post_id: int) -> None:
        response = session.get(f"{self.BASE_URL}/{post_id}")
        assert response.status_code == 200, f"200 for {post_id}, Received{response.status_code}"

    @pytest.mark.parametrize("post_id, user_id",[
        (1,1),
        (11,2),
    ])
    def test_get_specific_post_content(self, session: requests.Session, post_id:int,user_id:int) -> None:
        response = session.get(f"{self.BASE_URL}/{post_id}")
        post = response.json()

        assert post["id"] == post_id,f"expected{post_id}, got {post["id"]}"
        assert post["userId"] == user_id,f"expected{user_id},got{post["userId"]}"
        assert "title" in post and post["title"]
        assert "body" in post and post["body"]

    def test_create_new_post(self,session:requests.Session) -> None:
        new_data ={
            "title" : "New Title",
            "body" : "New Body",
            "userId" : 1
        }

        response = session.post(self.BASE_URL,json = new_data)
        assert response.status_code in [200,201], f"received status: {response.status_code}"

        my_post = response.json()

        assert my_post["title"] == new_data["title"]
        assert my_post["body"] == new_data["body"]
        assert my_post["userId"] == new_data["userId"]


    @pytest.mark.parametrize("update_data",[
        {"title":"New New","body":"new body"},
        {"title": "New title 2","userId": 2},
        ])
    def test_update_post(self,session: requests.Session, update_data: Dict[str,Any]) -> None:
        response = session.put(f"{self.BASE_URL}/1",json = update_data)
        assert response.status_code == 200,f"got{response.status_code}"

    def test_delete_post(self,session:requests.Session) -> None:
        response = session.delete(f"{self.BASE_URL}/1")
        assert response.status_code == 200,f"got {response.status_code}"


# Негативный тест
    def test_get_no_post(self,session:requests.Session) -> None:
        response = session.get(f"{self.BASE_URL}/2050")
        assert response.status_code == 404