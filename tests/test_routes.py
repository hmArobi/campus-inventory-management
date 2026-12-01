
from run import app


def test_required_routes_are_registered():
    routes = {
        rule.rule: rule.endpoint
        for rule in app.url_map.iter_rules()
    }

    assert routes["/products"] == "products.list_products"
    assert routes["/suppliers"] == "suppliers.list_suppliers"
    assert routes["/stock-in"] == "stock.add_stock"
    assert routes["/stock-out"] == "stock.add_stock_out"
    assert routes["/low-stock"] == "stock.low_stock_page"
