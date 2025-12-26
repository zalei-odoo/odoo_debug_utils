# pyright: reportAttributeAccessIssue=false
import logging, requests

_logger = logging.getLogger('http.dump')

def _trunc(content, limit=10000):
    """Truncate content to prevent log clutter."""
    if not content or len(content) <= limit: return content
    return (content[:limit] + b' ...') if isinstance(content, bytes) else (content[:limit] + ' ...')

# Monkey-patch requests.Session.request if not already done
if not getattr(requests.Session, '_orig_req', None):
    requests.Session._orig_req = requests.Session.request

    def _hook(self, *args, **kwargs):
        resp = self._orig_req(*args, **kwargs)
        req = resp.request
        _logger.info(
            "\n=== OUTGOING HTTP ===\n%s %s\nHeaders: %s\nBody: %s\n"
            "=== RESPONSE ===\n%s %s\nHeaders: %s\nBody: %s\n====================",
            req.method, req.url, dict(req.headers), _trunc(req.body),
            resp.status_code, resp.reason, dict(resp.headers), _trunc(resp.text),
        )
        return resp

    requests.Session.request = _hook
