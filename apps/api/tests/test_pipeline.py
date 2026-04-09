import io
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_rejects_unsupported_mime_types_for_malware_protection():
    # Only images and PDFs are allowed by the print preflight pipeline
    file_bytes = b"This is a fake payload"
    files = {"artifact": ("exploit.exe", io.BytesIO(file_bytes), "application/x-msdownload")}
    
    response = client.post("/api/v1/tasks", files=files)
    
    assert response.status_code == 415
    assert "Unsupported format" in response.json()["detail"]

def test_enforces_10mb_payload_limit_to_prevent_oom():
    # 11MB dummy image to trigger backpressure
    large_file_bytes = b"0" * (11 * 1024 * 1024)
    files = {"artifact": ("massive_image.png", io.BytesIO(large_file_bytes), "image/png")}
    
    response = client.post("/api/v1/tasks", files=files)
    
    assert response.status_code == 413
    assert "Artifact exceeds the 10MB processing limit" in response.json()["detail"]
