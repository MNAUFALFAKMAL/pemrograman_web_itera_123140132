from products_api.models.product import Product
from products_api.views.default import my_view
from products_api.views.notfound import notfound_view


def test_my_view_success(app_request):
    info = my_view(app_request)
    assert info == {"status": "ok", "service": "ProductsAPI"}


def test_notfound_view(app_request):
    info = notfound_view(app_request)
    assert app_request.response.status_int == 404
    assert info == {}


def test_product_model(dbsession):
    """Test product model."""
    product = Product(
        name="Test Product",
        price=10.99,
        sku="TEST123",
    )
    dbsession.add(product)
    dbsession.flush()

    assert product.id is not None
    assert product.created_at is not None
    assert product.is_active is True
