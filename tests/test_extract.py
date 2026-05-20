from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, MagicMock, patch
from app.api.deps import verify_session
from app.main import app
from app.schema.invoice import Invoice

client = TestClient(app)

@patch("app.api.routes.extract.extract_invoice", new_callable=AsyncMock)
def test_extract_success(mock_extract):
    app.dependency_overrides[verify_session] = lambda: "test-user"
    files = {"file": ("invoice.png", b"test image bytes", "image/png")}
    mock_extract.return_value = Invoice(invoice_number="1")
    response = client.post("/invoice/extract", files=files)
    assert response.status_code == 200

def test_invalid_file_type():
    app.dependency_overrides[verify_session] = lambda: "test-user"
    files = {"file": ("invoice.png", b"test image bytes", "xml")}
    response = client.post("/invoice/extract", files=files)
    assert response.status_code == 400

def test_invalid_token():
    app.dependency_overrides.clear()
    files = {"file": ("invoice.png", b"test image bytes", "image/png")}
    response = client.post("/invoice/extract", files=files, headers={
        "Authorization": "Bearer test-user"
    })
    assert response.status_code == 401

@patch("app.api.routes.extract.MAX_FILE_SIZE", 5)
def test_file_too_large():
    app.dependency_overrides[verify_session] = lambda: "test-user"
    files = {"file": ("invoice.png", b"test image bytes", "image/png")}
    response = client.post("/invoice/extract", files=files)
    assert response.status_code == 413

@patch("app.api.routes.extract.pdf2image.convert_from_bytes")
@patch("app.api.routes.extract.extract_invoice", new_callable=AsyncMock)
def test_pdf_extract_success(mock_extract, mock_pdf2image):
    app.dependency_overrides[verify_session] = lambda: "test-user"
    mock_image = MagicMock()
    mock_image.save = lambda buffer, format: buffer.write(b"fake png")
    mock_pdf2image.return_value = [mock_image]
    files = {"file": ("invoice.png", b"test pdf bytes", "application/pdf")}
    mock_extract.return_value = Invoice(invoice_number="1")
    response = client.post("/invoice/extract", files=files)
    assert response.status_code == 200