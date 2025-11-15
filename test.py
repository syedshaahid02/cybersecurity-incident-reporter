import os

BASE_PATH = r"E:\AI Projects\gemini api key project\cybersecurity"

expected_structure = {
    "app.py": "file",
    "config": {
        "__init__.py": "file",
        "settings.py": "file"
    },
    "src": {
        "__init__.py": "file",
        "llm_processor.py": "file",
        "report_generator.py": "file",
        "data_processor.py": "file",
        "langgraph_workflow.py": "file"
    },
    "templates": {
        "incident_template.json": "file",
        "compliance_templates": {}
    },
    "assets": {
        "images": {
            "logo.png": "file",
            "dashboard_icon.png": "file",
            "report_icon.png": "file"
        },
        "styles": {
            "custom.css": "file"
        }
    },
    "data": {
        "sample_logs.json": "file",
        "threat_intelligence.json": "file"
    },
    "outputs": {
        "reports": {}
    },
    "requirements.txt": "file",
    "README.md": "file"
}

def check_structure(base_path, structure, prefix=""):
    for name, item in structure.items():
        full_path = os.path.join(base_path, name)
        
        if item == "file":
            if not os.path.isfile(full_path):
                print(f"Missing File: {prefix}/{name}")
        else:
            if not os.path.isdir(full_path):
                print(f"Missing Directory: {prefix}/{name}")
            else:
                check_structure(full_path, item, prefix + "/" + name)

def main():
    print("Checking project structure...")
    check_structure(BASE_PATH, expected_structure)
    print("Check completed.")

if __name__ == "__main__":
    main()
