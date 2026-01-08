import pytest
from unittest.mock import patch
from app.models import Repo
REPO_DATA = {
    "owner": "fastapi",
    "name": "fastapi",
    "notes": "Fast web framework"
}

GITHUB_RESPONSE = {
    "description": "FastAPI framework, high performance, easy to learn, fast to code, ready for production",
    "stars": 50000,
    "url": "https://github.com/fastapi/fastapi"
}

@pytest.mark.asyncio
async def test_create_repo(client):
    with patch("app.routers.repos.fetch_github_repo_details", return_value=GITHUB_RESPONSE) as mock_fetch:
        response = await client.post("/repos/", json=REPO_DATA)
        assert response.status_code == 201
        data = response.json()
        assert data["owner"] == REPO_DATA["owner"]
        assert data["name"] == REPO_DATA["name"]
        assert data["description"] == GITHUB_RESPONSE["description"]
        assert "id" in data
        mock_fetch.assert_called_once_with("fastapi", "fastapi")

@pytest.mark.asyncio
async def test_create_repo_duplicate(client):
    with patch("app.routers.repos.fetch_github_repo_details", return_value=GITHUB_RESPONSE):
        await client.post("/repos/", json=REPO_DATA)
    with patch("app.routers.repos.fetch_github_repo_details", return_value=GITHUB_RESPONSE):
        response = await client.post("/repos/", json=REPO_DATA)
        assert response.status_code == 409

@pytest.mark.asyncio
async def test_get_repo(client):
    with patch("app.routers.repos.fetch_github_repo_details", return_value=GITHUB_RESPONSE):
        create_res = await client.post("/repos/", json=REPO_DATA)
        repo_id = create_res.json()["id"]

    response = await client.get(f"/repos/{repo_id}")
    assert response.status_code == 200
    assert response.json()["id"] == repo_id

@pytest.mark.asyncio
async def test_update_repo(client):
    with patch("app.routers.repos.fetch_github_repo_details", return_value=GITHUB_RESPONSE):
        create_res = await client.post("/repos/", json=REPO_DATA)
        repo_id = create_res.json()["id"]
    
    update_data = {"notes": "Updated Notes"}
    response = await client.put(f"/repos/{repo_id}", json=update_data)
    assert response.status_code == 200
    assert response.json()["notes"] == "Updated Notes"

@pytest.mark.asyncio
async def test_delete_repo(client):
    with patch("app.routers.repos.fetch_github_repo_details", return_value=GITHUB_RESPONSE):
        create_res = await client.post("/repos/", json=REPO_DATA)
        repo_id = create_res.json()["id"]
    
    response = await client.delete(f"/repos/{repo_id}")
    assert response.status_code == 204
    get_res = await client.get(f"/repos/{repo_id}")
    assert get_res.status_code == 404
