from app.zip_handler import extract_zip
zip_path="sample_projects/student.zip"
extract_to="sample_projects/extracted_project"

result=extract_zip(zip_path,extract_to)


print("Extraction successful!")
print("Extraction location",result)

print("files inside extracted folder")

for file in result.rglob("*"):
    print(file)