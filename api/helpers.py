"""Shared JSON response shapes: {"success": true, "data": ...} or {"success": false, "error": "..."}."""
from flask import jsonify, request


def ok(data, status=200):
    return jsonify({"success": True, "data": data}), status


def fail(message, status=400):
    return jsonify({"success": False, "error": message}), status


def json_body():
    """Return the JSON object sent by the client, or None if it is missing/invalid."""
    body = request.get_json(silent=True)
    return body if isinstance(body, dict) else None
