import pytest
from fastapi.testclient import TestClient
import sys
import os

# Add app directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.main import app

client = TestClient(app)


def test_health_check():
    """Test the root health check endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "online"
    assert data["service"] == "Flexi Assortment Optimization API"


def test_get_all_clusters():
    """Test the endpoint to get all clusters"""
    response = client.get("api/v1/clusters/")
    assert response.status_code == 200
    data = response.json()
    assert data["total_clusters"] == 4
    assert len(data["clusters"]) == 4
    assert data["clusters"][0]["nombre"] == "Flagship Regional"


def test_get_store_cluster_success():
    """Test getting cluster for a valid store"""
    response = client.get("api/v1/clusters/TDA001")
    assert response.status_code == 200
    data = response.json()
    assert data["codigo_tienda"] == "TDA001"
    assert data["cluster_nombre"] == "Flagship Metropolitano"
    assert len(data["similares"]) > 0


def test_get_store_cluster_not_found():
    """Test getting cluster for an invalid store"""
    response = client.get("api/v1/clusters/TDA999")
    assert response.status_code == 404
    assert "Tienda TDA999 no encontrada" in response.json()["detail"]


def test_optimize_assortment_get():
    """Test assortment optimization via GET request"""
    response = client.get("api/v1/assortment/TDA001?max_skus=80&min_skus_categoria=5")
    assert response.status_code == 200
    data = response.json()
    assert data["store_id"] == "TDA001"
    assert data["status"] == "Optimal"
    assert data["resumen"]["total_skus"] == 80
    assert len(data["surtido_recomendado"]) == 80
    assert data["por_categoria"]["Hombre"]["skus"] >= 5


def test_optimize_assortment_post():
    """Test assortment optimization via POST request"""
    request_body = {
        "store_id": "TDA015",  # Regular, Regional
        "max_skus": 60,
        "min_skus_categoria": 8
    }
    response = client.post("api/v1/assortment/optimize", json=request_body)
    assert response.status_code == 200
    data = response.json()
    assert data["store_id"] == "TDA015"
    assert data["cluster"] == "Regular Regional"
    assert data["resumen"]["total_skus"] == 60


def test_optimization_constraints():
    """Test if optimization respects constraints"""
    # Test max_skus
    response = client.get("api/v1/assortment/TDA005?max_skus=50") # Outlet
    assert response.status_code == 200
    assert response.json()["resumen"]["total_skus"] <= 50

    # Test min_skus_categoria
    response = client.get("api/v1/assortment/TDA005?min_skus_categoria=12")
    data = response.json()
    assert data["status"] == "Optimal"
    for cat_data in data["por_categoria"].values():
        assert cat_data["skus"] >= 12


@pytest.mark.parametrize("store_id, expected_cluster", [
    ("TDA006", "Flagship Regional"),
    ("TDA013", "Regular Regional"),
    ("TDA002", "Flagship Metropolitano"),
    ("TDA011", "Outlet"),
])
def test_all_clusters(store_id, expected_cluster):
    """Test cluster assignment for one store from each cluster"""
    response = client.get(f"api/v1/clusters/{store_id}")
    assert response.status_code == 200
    assert response.json()["cluster_nombre"] == expected_cluster

