import requests
import sqlite3
import os
import hashlib

BACKEND_URL = "http://localhost:8000"
SQLITE_PATH = "d:/antigravity-project/trabajo final/backend/database.sqlite"

def test_upload_and_persistence():
    file_name = "test_verify.txt"
    content = b"Verification content for checksum and database registration."
    with open(file_name, "wb") as f:
        f.write(content)
    
    expected_checksum = hashlib.sha256(content).hexdigest()
    
    try:
        # Upload
        with open(file_name, "rb") as f:
            files = {"file": (file_name, f)}
            response = requests.post(f"{BACKEND_URL}/documentos/upload", files=files)
            print("Upload Response:", response.json())
            assert response.json()["success"] == True

        # Verify in DB
        conn = sqlite3.connect(SQLITE_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT filename, checksum FROM documentos WHERE filename = ?", (file_name,))
        row = cursor.fetchone()
        conn.close()
        
        print(f"DB Record: {row}")
        assert row is not None
        assert row[0] == file_name
        assert row[1] == expected_checksum
        print("Persistence Verification SUCCESSFUL")

        # Verify List API
        response = requests.get(f"{BACKEND_URL}/documentos/list")
        print("List API Sample Item:", response.json()["data"][0])
        assert any(doc["filename"] == file_name for doc in response.json()["data"])
        print("Listing Verification SUCCESSFUL")

    except Exception as e:
        print(f"Verification FAILED: {e}")
    finally:
        if os.path.exists(file_name):
            os.remove(file_name)

if __name__ == "__main__":
    test_upload_and_persistence()
