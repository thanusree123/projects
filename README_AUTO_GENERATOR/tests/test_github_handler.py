
from app.github_handler import get_repository_info

data = get_repository_info("psf", "requests")

print("Repository name:", data["name"])
print("Full name:", data["full_name"])
print("Description:", data["description"])
print("Programming language:", data["language"])
