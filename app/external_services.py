import httpx
from app.exceptions import ExternalAPIException, RepoNotFoundException

GITHUB_API_URL = "https://api.github.com/repos"

async def fetch_github_repo_details(owner: str, name: str) -> dict:
    url = f"{GITHUB_API_URL}/{owner}/{name}"
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, timeout=10.0)
        except httpx.RequestError as e:
            raise ExternalAPIException(f"Failed to connect to GitHub: {str(e)}")

        if response.status_code == 404:
            raise RepoNotFoundException(f"Repository {owner}/{name} not found on GitHub")
        
        if response.status_code != 200:
            raise ExternalAPIException(f"GitHub API Error: {response.status_code} - {response.text}", status_code=response.status_code)
        
        data = response.json()
        return {
            "description": data.get("description"),
            "stars": data.get("stargazers_count", 0),
            "url": data.get("html_url")
        }
