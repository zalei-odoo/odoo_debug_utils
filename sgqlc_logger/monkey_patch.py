import logging
import json
from sgqlc.endpoint.requests import RequestsEndpoint

_logger = logging.getLogger('http.dump')

def _trunc(content, limit=10000):
    if not content or len(content) <= limit:
        return content
    return (content[:limit] + ' ...') if isinstance(content, str) else (content[:limit] + b' ...')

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
            json.dumps(variables or {}, indent=2),
            _trunc(formatted_query)
        )
        resp = self._orig_call(query, variables, operation_name, extra_headers, timeout)
        _logger.info(
            "\n=== GRAPHQL RESPONSE ===\nBody: %s\n========================",
            _trunc(json.dumps(resp, indent=2))
        )
        return resp

    RequestsEndpoint.__call__ = _sgqlc_hook
