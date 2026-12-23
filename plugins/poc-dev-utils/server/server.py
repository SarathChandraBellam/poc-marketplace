#!/usr/bin/env python3
"""Small stdio MCP server that uses only the Python standard library.

Messages are JSON-RPC 2.0, one per line. For a real server, use an official MCP
SDK; this one is written by hand so the sample runs with nothing to install.
"""
import base64
import hashlib
import json
import sys
import uuid

PROTOCOL_VERSIONS = ("2025-06-18", "2025-03-26", "2024-11-05")


def generate_uuid(args):
    count = args.get("count", 1)
    if type(count) is not int or not 1 <= count <= 100:
        raise ValueError("count must be an integer from 1 to 100")
    return "\n".join(str(uuid.uuid4()) for _ in range(count))


def hash_text(args):
    algorithm = args.get("algorithm", "sha256")
    if algorithm not in ("sha256", "sha512"):
        raise ValueError("algorithm must be sha256 or sha512")
    return hashlib.new(algorithm, args["text"].encode()).hexdigest()


def base64_convert(args):
    if args["mode"] == "encode":
        return base64.b64encode(args["text"].encode()).decode()
    if args["mode"] == "decode":
        return base64.b64decode(args["text"], validate=True).decode()
    raise ValueError("mode must be encode or decode")


def schema(required=(), **properties):
    return {"type": "object", "properties": properties, "required": list(required)}


TOOLS = {
    "generate_uuid": (
        generate_uuid, "Generate one or more random UUIDs (version 4).",
        schema(count={"type": "integer", "minimum": 1, "maximum": 100, "default": 1})),
    "hash_text": (
        hash_text, "Hash UTF-8 text and return the hex digest.",
        schema(["text"], text={"type": "string"},
               algorithm={"type": "string", "enum": ["sha256", "sha512"], "default": "sha256"})),
    "base64_convert": (
        base64_convert, "Encode UTF-8 text to Base64, or decode it.",
        schema(["text", "mode"], text={"type": "string"},
               mode={"type": "string", "enum": ["encode", "decode"]})),
}


def call_tool(params):
    handler = TOOLS[params["name"]][0]
    try:
        text, is_error = handler(params.get("arguments") or {}), False
    except KeyError as error:
        text, is_error = f"Missing argument: {error.args[0]}", True
    except (ValueError, AttributeError, TypeError) as error:
        text, is_error = f"Invalid input: {error}", True
    return {"content": [{"type": "text", "text": text}], "isError": is_error}


def handle(message):
    """Return the response to a message, or None for a notification."""
    if "id" not in message:
        return None
    method, params = message.get("method"), message.get("params") or {}
    response = {"jsonrpc": "2.0", "id": message["id"]}
    if method == "initialize":
        asked = params.get("protocolVersion")
        response["result"] = {
            "protocolVersion": asked if asked in PROTOCOL_VERSIONS else PROTOCOL_VERSIONS[0],
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "poc-dev-utils", "version": "0.1.0"},
        }
    elif method == "ping":
        response["result"] = {}
    elif method == "tools/list":
        response["result"] = {"tools": [
            {"name": name, "description": description, "inputSchema": input_schema}
            for name, (_, description, input_schema) in TOOLS.items()]}
    elif method == "tools/call" and params.get("name") in TOOLS:
        response["result"] = call_tool(params)
    elif method == "tools/call":
        response["error"] = {"code": -32602, "message": f"Unknown tool: {params.get('name')}"}
    else:
        response["error"] = {"code": -32601, "message": f"Method not found: {method}"}
    return response


def main():
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            response = handle(json.loads(line))
        except json.JSONDecodeError:
            response = {"jsonrpc": "2.0", "id": None,
                        "error": {"code": -32700, "message": "Parse error"}}
        if response is not None:
            print(json.dumps(response), flush=True)


if __name__ == "__main__":
    main()
