import requests
import os

BASE_URL = "http://localhost:8000/documentos/upload"

def test_upload_success():
    # Crear un archivo temporal para probar
    test_file_path = "test_document.txt"
    with open(test_file_path, "w") as f:
        f.write("Este es un archivo de prueba para el feature de documentos.")
    
    print(f"Testing upload with file: {test_file_path}")
    try:
        with open(test_file_path, "rb") as f:
            files = {'file': (test_file_path, f)}
            response = requests.post(BASE_URL, files=files)
            
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
    except Exception as e:
        print(f"Error connecting to server: {e}. Make sure the server is running.")
    finally:
        if os.path.exists(test_file_path):
            os.remove(test_file_path)

if __name__ == "__main__":
    test_upload_success()
