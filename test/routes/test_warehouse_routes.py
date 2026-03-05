"""
Unit tests for Warehouse routes (consume-style, read-only).
"""
import unittest
from unittest.mock import patch
from flask import Flask
from src.routes.warehouse_routes import create_warehouse_routes


class TestWarehouseRoutes(unittest.TestCase):
    """Test cases for Warehouse routes."""

    def setUp(self):
        """Set up the Flask test client and app context."""
        self.app = Flask(__name__)
        self.app.register_blueprint(
            create_warehouse_routes(),
            url_prefix="/api/warehouse",
        )
        self.client = self.app.test_client()

        self.mock_token = {"user_id": "test_user", "roles": ["developer"]}
        self.mock_breadcrumb = {"at_time": "sometime", "correlation_id": "correlation_ID"}

    @patch("src.routes.warehouse_routes.create_flask_token")
    @patch("src.routes.warehouse_routes.create_flask_breadcrumb")
    @patch("src.routes.warehouse_routes.WarehouseService.get_warehouses")
    def test_get_warehouses_success(
        self,
        mock_get_warehouses,
        mock_create_breadcrumb,
        mock_create_token,
    ):
        """Test GET /api/warehouse for successful response."""
        mock_create_token.return_value = self.mock_token
        mock_create_breadcrumb.return_value = self.mock_breadcrumb

        mock_get_warehouses.return_value = {
            "items": [
                {"_id": "123", "name": "warehouse1"},
                {"_id": "456", "name": "warehouse2"},
            ],
            "limit": 10,
            "has_more": False,
            "next_cursor": None,
        }

        response = self.client.get("/api/warehouse")

        self.assertEqual(response.status_code, 200)
        data = response.json
        self.assertIsInstance(data, dict)
        self.assertIn("items", data)
        self.assertEqual(len(data["items"]), 2)
        mock_get_warehouses.assert_called_once_with(
            self.mock_token,
            self.mock_breadcrumb,
            name=None,
            after_id=None,
            limit=10,
            sort_by="name",
            order="asc",
        )

    @patch("src.routes.warehouse_routes.create_flask_token")
    @patch("src.routes.warehouse_routes.create_flask_breadcrumb")
    @patch("src.routes.warehouse_routes.WarehouseService.get_warehouses")
    def test_get_warehouses_with_name_filter(
        self,
        mock_get_warehouses,
        mock_create_breadcrumb,
        mock_create_token,
    ):
        """Test GET /api/warehouse with name query parameter."""
        mock_create_token.return_value = self.mock_token
        mock_create_breadcrumb.return_value = self.mock_breadcrumb

        mock_get_warehouses.return_value = {
            "items": [{"_id": "123", "name": "test-warehouse"}],
            "limit": 10,
            "has_more": False,
            "next_cursor": None,
        }

        response = self.client.get("/api/warehouse?name=test")

        self.assertEqual(response.status_code, 200)
        data = response.json
        self.assertIsInstance(data, dict)
        self.assertIn("items", data)
        self.assertEqual(len(data["items"]), 1)
        mock_get_warehouses.assert_called_once_with(
            self.mock_token,
            self.mock_breadcrumb,
            name="test",
            after_id=None,
            limit=10,
            sort_by="name",
            order="asc",
        )

    @patch("src.routes.warehouse_routes.create_flask_token")
    @patch("src.routes.warehouse_routes.create_flask_breadcrumb")
    @patch("src.routes.warehouse_routes.WarehouseService.get_warehouse")
    def test_get_warehouse_success(
        self,
        mock_get_warehouse,
        mock_create_breadcrumb,
        mock_create_token,
    ):
        """Test GET /api/warehouse/<id> for successful response."""
        mock_create_token.return_value = self.mock_token
        mock_create_breadcrumb.return_value = self.mock_breadcrumb

        mock_get_warehouse.return_value = {
            "_id": "123",
            "name": "warehouse1",
        }

        response = self.client.get("/api/warehouse/123")

        self.assertEqual(response.status_code, 200)
        data = response.json
        self.assertEqual(data["_id"], "123")
        mock_get_warehouse.assert_called_once_with(
            "123", self.mock_token, self.mock_breadcrumb
        )

    @patch("src.routes.warehouse_routes.create_flask_token")
    @patch("src.routes.warehouse_routes.create_flask_breadcrumb")
    @patch("src.routes.warehouse_routes.WarehouseService.get_warehouse")
    def test_get_warehouse_not_found(
        self,
        mock_get_warehouse,
        mock_create_breadcrumb,
        mock_create_token,
    ):
        """Test GET /api/warehouse/<id> when document is not found."""
        from api_utils.flask_utils.exceptions import HTTPNotFound

        mock_create_token.return_value = self.mock_token
        mock_create_breadcrumb.return_value = self.mock_breadcrumb

        mock_get_warehouse.side_effect = HTTPNotFound(
            "Warehouse 999 not found"
        )

        response = self.client.get("/api/warehouse/999")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json["error"], "Warehouse 999 not found")

    @patch("src.routes.warehouse_routes.create_flask_token")
    def test_get_warehouses_unauthorized(self, mock_create_token):
        """Test GET /api/warehouse when token is invalid."""
        from api_utils.flask_utils.exceptions import HTTPUnauthorized

        mock_create_token.side_effect = HTTPUnauthorized("Invalid token")

        response = self.client.get("/api/warehouse")

        self.assertEqual(response.status_code, 401)
        self.assertIn("error", response.json)


if __name__ == "__main__":
    unittest.main()
