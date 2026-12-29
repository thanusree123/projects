
import requests
def get_repository_info(owner, repo):

    url = f"https://api.github.com/repos/{owner}/{repo}"

    response = requests.get(url, timeout=15)

    response.raise_for_status()

    return response.json()
