
from app.github_handler import get_repository_info

data = get_repository_info("psf", "requests")

print("Repository name:", data["name"])
print("Full name:", data["full_name"])
print("Description:", data["description"])
print("Programming language:", data["language"])

from app.github_handler import get_repository_contents

contents = get_repository_contents("psf", "requests")

print("\nRepository contents:")

for item in contents:
    print(item["name"], "-", item["type"])


from app.github_handler import get_repository_files

files = get_repository_files(
    "psf",
    "requests",
    "src/requests"
)

print("\nAll retrieved files:")

for file in files:
    print(file["path"])

print("\nTotal files:", len(files))