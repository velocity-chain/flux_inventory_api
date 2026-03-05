"""
Warehouse routes for Flask API.

Provides endpoints for Warehouse domain:
- GET /api/warehouse - Get all warehouse documents
- GET /api/warehouse/<id> - Get a specific warehouse document by ID
"""
from flask import Blueprint, jsonify, request
from api_utils.flask_utils.token import create_flask_token
from api_utils.flask_utils.breadcrumb import create_flask_breadcrumb
from api_utils.flask_utils.route_wrapper import handle_route_exceptions
from src.services.warehouse_service import WarehouseService

import logging
logger = logging.getLogger(__name__)


def create_warehouse_routes():
    """
    Create a Flask Blueprint exposing warehouse endpoints.
    
    Returns:
        Blueprint: Flask Blueprint with warehouse routes
    """
    warehouse_routes = Blueprint('warehouse_routes', __name__)
    
    @warehouse_routes.route('', methods=['GET'])
    @handle_route_exceptions
    def get_warehouses():
        """
        GET /api/warehouse - Retrieve infinite scroll batch of sorted, filtered warehouse documents.
        
        Query Parameters:
            name: Optional name filter
            after_id: Cursor for infinite scroll (ID of last item from previous batch, omit for first request)
            limit: Items per batch (default: 10, max: 100)
            sort_by: Field to sort by (default: 'name')
            order: Sort order 'asc' or 'desc' (default: 'asc')
        
        Returns:
            JSON response with infinite scroll results: {
                'items': [...],
                'limit': int,
                'has_more': bool,
                'next_cursor': str|None
            }
        
        Raises:
            400 Bad Request: If invalid parameters provided
        """
        token = create_flask_token()
        breadcrumb = create_flask_breadcrumb(token)
        
        # Get query parameters
        name = request.args.get('name')
        after_id = request.args.get('after_id')
        limit = request.args.get('limit', 10, type=int)
        sort_by = request.args.get('sort_by', 'name')
        order = request.args.get('order', 'asc')
        
        # Service layer validates parameters and raises HTTPBadRequest if invalid
        # @handle_route_exceptions decorator will catch and format the exception
        result = WarehouseService.get_warehouses(
            token, 
            breadcrumb, 
            name=name,
            after_id=after_id,
            limit=limit,
            sort_by=sort_by,
            order=order
        )
        
        logger.info(f"get_warehouses Success {str(breadcrumb['at_time'])}, {breadcrumb['correlation_id']}")
        return jsonify(result), 200
    
    @warehouse_routes.route('/<warehouse_id>', methods=['GET'])
    @handle_route_exceptions
    def get_warehouse(warehouse_id):
        """
        GET /api/warehouse/<id> - Retrieve a specific warehouse document by ID.
        
        Args:
            warehouse_id: The warehouse ID to retrieve
            
        Returns:
            JSON response with the warehouse document
        """
        token = create_flask_token()
        breadcrumb = create_flask_breadcrumb(token)
        
        warehouse = WarehouseService.get_warehouse(warehouse_id, token, breadcrumb)
        logger.info(f"get_warehouse Success {str(breadcrumb['at_time'])}, {breadcrumb['correlation_id']}")
        return jsonify(warehouse), 200
    
    logger.info("Warehouse Flask Routes Registered")
    return warehouse_routes