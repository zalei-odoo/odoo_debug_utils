import json
import logging
import re

from sgqlc.endpoint.requests import RequestsEndpoint

_logger = logging.getLogger('http.dump')

# Long base64 runs (file uploads in variables, binary fields in responses)
BASE64_RE = re.compile(r'[A-Za-z0-9+/\\]{512,}={0,2}')


def _json_default(value):
    if isinstance(value, (bytes, bytearray)):
        return f'<BINARY {len(value)} bytes>'
    return str(value)


def _trunc(content, limit=10000):
    if not content:
        return content
    content = BASE64_RE.sub(lambda m: f'<BASE64 {len(m.group())} chars>', content)
    if len(content) <= limit:
        return content
    return content[:limit] + f' ... <{len(content) - limit} more chars>'

def _format_graphql_query(query_str):
    formatted = []
    indent = 0
    for line in query_str.strip().split('\n'):
        line = line.strip()
        if not line:
            continue
        if line.startswith('}'):
            indent = max(0, indent - 1)
        formatted.append('  ' * indent + line)
        if line.endswith('{'):
            indent += 1
    return '\n'.join(formatted)

if not getattr(RequestsEndpoint, '_orig_call', None):
    RequestsEndpoint._orig_call = RequestsEndpoint.__call__

    def _sgqlc_hook(self, query, variables=None, operation_name=None, extra_headers=None, timeout=None):
        query_str = bytes(query).decode('utf-8') if hasattr(query, '__bytes__') else str(query)
        formatted_query = _format_graphql_query(query_str)
        _logger.info(
            "\n=== OUTGOING GRAPHQL ===\nURL: %s\nOperation: %s\nHeaders: %s\nVariables: %s\nQuery:\n%s\n",
            self.url,
            operation_name,
            json.dumps(extra_headers or {}),
            _trunc(json.dumps(variables or {}, indent=2, default=_json_default)),
            _trunc(formatted_query)
        )
        resp = self._orig_call(query, variables, operation_name, extra_headers, timeout)
        _logger.info(
            "\n=== GRAPHQL RESPONSE ===\nBody: %s\n========================",
            _trunc(json.dumps(resp, indent=2, default=_json_default))
        )
        return resp

    RequestsEndpoint.__call__ = _sgqlc_hook
