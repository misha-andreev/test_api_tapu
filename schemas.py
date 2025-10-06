"""
JSON schemas for API response validation.
Based on actual API behavior (deviates from ТЗ - see BR-4).
Author: Misha Andreev

Note: API returns different field names than specified in ТЗ:
- Expected per ТЗ: "success", "result"
- Actual API returns: "isSuccess", "idList" (for /users endpoint)
"""

# Schema for GET /api/test/users?gender={gender} response
USER_ID_LIST_RESPONSE_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "required": ["isSuccess", "errorCode", "errorMessage", "idList"],  # ТЗ expects: "success", "result"
    "properties": {
        "isSuccess": {  # ТЗ expects: "success"
            "type": "boolean",
            "description": "Indicates whether the request was successful"
        },
        "errorCode": {
            "type": "integer",
            "description": "Error code (0 for success)"
        },
        "errorMessage": {
            "type": ["string", "null"],
            "description": "Error message (null on success)"
        },
        "idList": {  # ТЗ expects: "result"
            "type": "array",
            "items": {
                "type": "integer"
            },
            "description": "List of user IDs matching the criteria"
        }
    },
    "additionalProperties": False
}

# Schema for User object
# Note: API returns id and age as integers, but ТЗ specifies strings (BR-9)
USER_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "required": ["id", "name", "gender", "age", "city", "registrationDate"],
    "properties": {
        "id": {
            "type": "integer",  # ТЗ expects: "string"
            "description": "User ID"
        },
        "name": {
            "type": "string",
            "description": "User name"
        },
        "gender": {
            "type": "string",
            "description": "User gender (expected: male or female, but API also has magic/McCloud - BR-10)"
        },
        "age": {
            "type": "integer",  # ТЗ expects: "string"
            "description": "User age"
        },
        "city": {
            "type": "string",
            "description": "User city"
        },
        "registrationDate": {
            "type": "string",
            "format": "date-time",
            "pattern": r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?$",
            "description": "User registration date in ISO 8601 format"
        }
    },
    "additionalProperties": False
}

# Schema for GET /api/test/user/{id} response
# Note: API returns "isSuccess" and "user" instead of "success" and "result" (BR-4)
USER_RESPONSE_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "required": ["isSuccess", "errorCode", "errorMessage", "user"],  # ТЗ expects: "success", "result"
    "properties": {
        "isSuccess": {  # ТЗ expects: "success"
            "type": "boolean",
            "description": "Indicates whether the request was successful"
        },
        "errorCode": {
            "type": "integer",
            "description": "Error code (0 for success)"
        },
        "errorMessage": {
            "type": ["string", "null"],
            "description": "Error message (null on success)"
        },
        "user": {  # ТЗ expects: "result"
            "oneOf": [
                {"$ref": "#/definitions/User"},
                {"type": "null"}
            ],
            "description": "User object (null if user not found)"
        }
    },
    "additionalProperties": False,
    "definitions": {
        "User": USER_SCHEMA
    }
}

# Schema for error responses (500, 400, etc.)
ERROR_RESPONSE_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "properties": {
        "timestamp": {
            "type": "string",
            "format": "date-time"
        },
        "status": {
            "type": "integer"
        },
        "error": {
            "type": "string"
        },
        "message": {
            "type": "string"
        },
        "path": {
            "type": "string"
        }
    },
    "additionalProperties": True
}
