"""OpenAPI/Swagger documentation."""
from flask import jsonify
from app.api import api_bp

# Simple OpenAPI spec (can be enhanced with flask-swagger-ui)
OPENAPI_SPEC = {
    "openapi": "3.0.0",
    "info": {
        "title": "Fashion PLM API",
        "version": "1.0.0",
        "description": "Fashion Product Lifecycle Management System API"
    },
    "servers": [
        {
            "url": "http://localhost:5000/api",
            "description": "Development server"
        }
    ],
    "paths": {
        "/garments": {
            "get": {
                "summary": "List garments",
                "parameters": [
                    {"name": "lifecycle_state", "in": "query", "schema": {"type": "string"}},
                    {"name": "search", "in": "query", "schema": {"type": "string"}},
                    {"name": "page", "in": "query", "schema": {"type": "integer", "default": 1}},
                    {"name": "page_size", "in": "query", "schema": {"type": "integer", "default": 20}},
                ],
                "responses": {"200": {"description": "Success"}}
            },
            "post": {
                "summary": "Create garment",
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "name": {"type": "string"},
                                    "description": {"type": "string"},
                                    "lifecycle_state": {"type": "string"},
                                    "base_garment_id": {"type": "integer"}
                                }
                            }
                        }
                    }
                },
                "responses": {"201": {"description": "Created"}}
            }
        },
        "/garments/{id}": {
            "get": {"summary": "Get garment", "responses": {"200": {"description": "Success"}}},
            "put": {"summary": "Update garment", "responses": {"200": {"description": "Success"}}},
            "delete": {"summary": "Delete garment", "responses": {"204": {"description": "Deleted"}}}
        },
        "/garments/{id}/transition": {
            "post": {
                "summary": "Transition garment state",
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "to_state": {"type": "string"}
                                }
                            }
                        }
                    }
                },
                "responses": {"200": {"description": "Success"}}
            }
        },
        "/garments/{id}/variations": {
            "post": {
                "summary": "Create variation",
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "name": {"type": "string"},
                                    "description": {"type": "string"}
                                }
                            }
                        }
                    }
                },
                "responses": {"201": {"description": "Created"}}
            }
        },
        "/materials": {
            "get": {"summary": "List materials", "responses": {"200": {"description": "Success"}}},
            "post": {"summary": "Create material", "responses": {"201": {"description": "Created"}}}
        },
        "/attributes": {
            "get": {"summary": "List attributes", "responses": {"200": {"description": "Success"}}},
            "post": {"summary": "Create attribute", "responses": {"201": {"description": "Created"}}}
        },
        "/suppliers": {
            "get": {"summary": "List suppliers", "responses": {"200": {"description": "Success"}}},
            "post": {"summary": "Create supplier", "responses": {"201": {"description": "Created"}}}
        }
    }
}


@api_bp.route('/docs')
def api_docs():
    """Return OpenAPI spec."""
    return jsonify(OPENAPI_SPEC)


@api_bp.route('/openapi.json')
def openapi_json():
    """Return OpenAPI spec as JSON."""
    return jsonify(OPENAPI_SPEC)

