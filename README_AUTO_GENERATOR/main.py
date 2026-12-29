from app.project_info import get_project_name, get_project_description


def main():
    name = get_project_name()
    description = get_project_description()

    print("Project:", name)
    print("Description:", description)


if __name__ == "__main__":
    main()