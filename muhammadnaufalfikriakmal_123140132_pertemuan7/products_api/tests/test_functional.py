from products_api.models.product import Product


def test_home(testapp):
    res = testapp.get("/", status=200)
    assert res.json == {"status": "ok", "service": "ProductsAPI"}


def test_notfound(testapp):
    res = testapp.get("/badurl", status=404)
    assert res.status_code == 404


def test_products_api_get_products(testapp_func):
    """Test GET /api/v1/products returns empty list initially."""
    res = testapp_func.get("/api/v1/products", status=200)
    assert res.json == []


def test_products_api_create_product(testapp_func):
    """Test POST /api/v1/products creates a new product."""
    payload = {
        "name": "New Product",
        "description": "A great new product",
        "price": 99.99,
        "sku": "NP1234",
        "is_active": True,
    }
    res = testapp_func.post_json("/api/v1/products", payload, status=201)
    assert res.json["name"] == "New Product"
    assert res.json["sku"] == "NP1234"
    assert res.json["price"] == 99.99
    assert res.json["is_active"] is True
    assert "id" in res.json
    assert "created_at" in res.json


def test_products_api_create_duplicate_sku(testapp_func):
    """Test POST /api/v1/products with duplicate SKU returns 400."""
    payload = {
        "name": "Product 1",
        "price": 10.00,
        "sku": "DUP001",
    }
    testapp_func.post_json("/api/v1/products", payload, status=201)

    # Try to create another product with same SKU
    payload2 = {
        "name": "Product 2",
        "price": 20.00,
        "sku": "DUP001",
    }
    res = testapp_func.post_json("/api/v1/products", payload2, status=400)
    assert "errors" in res.json
    assert "sku" in res.json["errors"]


def test_products_api_get_product_by_id(testapp_func):
    """Test GET /api/v1/products/{id} returns product."""
    # Create product via API
    payload = {"name": "Test Product", "price": 15.00, "sku": "GET001"}
    create_res = testapp_func.post_json("/api/v1/products", payload, status=201)
    product_id = create_res.json["id"]

    res = testapp_func.get(f"/api/v1/products/{product_id}", status=200)
    assert res.json["id"] == product_id
    assert res.json["name"] == "Test Product"
    assert res.json["sku"] == "GET001"


def test_products_api_get_nonexistent_product(testapp_func):
    """Test GET /api/v1/products/{id} returns 404 for non-existent product."""
    res = testapp_func.get("/api/v1/products/99999", status=404)
    assert res.status_code == 404


def test_products_api_update_product(testapp_func):
    """Test PUT /api/v1/products/{id} updates product."""
    # Create product via API
    payload = {"name": "Original", "price": 10.00, "sku": "UPD001"}
    create_res = testapp_func.post_json("/api/v1/products", payload, status=201)
    product_id = create_res.json["id"]

    res = testapp_func.put_json(
        f"/api/v1/products/{product_id}",
        {"name": "Updated Name", "price": 20.00},
        status=200,
    )
    assert res.json["name"] == "Updated Name"
    assert res.json["price"] == 20.00
    assert res.json["sku"] == "UPD001"  # SKU should not change


def test_products_api_delete_product(testapp_func):
    """Test DELETE /api/v1/products/{id} soft deletes product."""
    # Create product via API
    payload = {"name": "To Delete", "price": 5.00, "sku": "DEL001"}
    create_res = testapp_func.post_json("/api/v1/products", payload, status=201)
    product_id = create_res.json["id"]

    res = testapp_func.delete(f"/api/v1/products/{product_id}", status=204)
    assert res.status_code == 204

    # Product should no longer appear in list (soft delete)
    res = testapp_func.get("/api/v1/products", status=200)
    assert len(res.json) == 0
