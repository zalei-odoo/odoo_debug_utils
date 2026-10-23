# pyright: reportAttributeAccessIssue=false
import logging
import re

import requests

_logger = logging.getLogger('http.dump')

# Long base64 runs (images, PDFs, attachments embedded in JSON). JSON from
# PHP-like servers may escape slashes as "\/", hence the backslash in the class.
BASE64_RE = re.compile(r'[A-Za-z0-9+/\\]{512,}={0,2}')
TEXT_CTYPE_MARKERS = ('text/', 'json', 'xml', 'javascript', 'x-www-form-urlencoded', 'graphql')


def _strip_base64(text):
    return BASE64_RE.sub(lambda m: f'<BASE64 {len(m.group())} chars>', text)


def _is_binary_ctype(ctype):
    ctype = (ctype or '').lower()
    return bool(ctype) and not any(marker in ctype for marker in TEXT_CTYPE_MARKERS)


def _trunc(content, limit=10000):
    """Truncate content to prevent log clutter."""
    if not content or len(content) <= limit:
        return content
    return content[:limit] + f' ... <{len(content) - limit} more chars>'


def _format_body(body, ctype):
    """Return a log-safe representation of a request/response body."""
    if body is None:
        return None
    if not isinstance(body, (bytes, str)):
        # Generators / file objects passed as `data=` (streamed upload)
        return f'<STREAM {type(body).__name__}>'
    if _is_binary_ctype(ctype) or 'multipart/' in (ctype or '').lower():
        return f'<BINARY {ctype}, {len(body)} bytes>'
    if isinstance(body, bytes):
        try:
            body = body.decode('utf-8')
        except UnicodeDecodeError:
            return f'<BINARY {ctype or "unknown"}, {len(body)} bytes>'
    if '\x00' in body:
        return f'<BINARY {ctype or "unknown"}, {len(body)} chars>'
    return _trunc(_strip_base64(body))


def _format_response_body(resp, stream):
    ctype = resp.headers.get('Content-Type', '')
    if stream:
        # Reading .content here would consume the stream the caller expects to iterate
        return f'<STREAM {ctype or "unknown"}, Content-Length: {resp.headers.get("Content-Length", "?")}>'
    return _format_body(resp.content, ctype)


# Monkey-patch requests.Session.request if not already done
if not getattr(requests.Session, '_orig_req', None):
    requests.Session._orig_req = requests.Session.request

    def _hook(self, *args, **kwargs):
        resp = self._orig_req(*args, **kwargs)
        try:
            req = resp.request
            _logger.info(
                "\n=== OUTGOING HTTP ===\n%s %s\nHeaders: %s\nBody: %s\n"
                "=== RESPONSE ===\n%s %s\nHeaders: %s\nBody: %s\n====================",
                req.method, req.url, dict(req.headers),
                _format_body(req.body, req.headers.get('Content-Type', '')),
                resp.status_code, resp.reason, dict(resp.headers),
                _format_response_body(resp, kwargs.get('stream')),
            )
        except Exception as e:  # noqa: BLE001 - logging must never break the request
            _logger.error("Outgoing HTTP log error: %s", e)
        return resp

    requests.Session.request = _hook
