import json
import logging
import re
import uuid

from odoo import models
from odoo.http import request

_logger = logging.getLogger("CONTROLLER_LOG")

# Methods and paths to exclude from full JSON logging
NOISY_METHODS = {
    'web_read', 'web_search_read', 'search_read', 'read', 'read_group',
    'get_views', 'load_views', 'load_menus', 'onchange',
    'check_access_rights', 'systray_get_activities', 'message_fetch',
    'render_dashboard_element', 'init_messaging', 'manifest.webmanifest', 
    'get_session_info', 'web', 'has_group', 'load', 'load_message_failures',
    'service-worker.js', 'websocket_worker_bundle'
}

# Long base64 runs (thumbnails, attachments, PDFs) inside params/JSON bodies
BASE64_RE = re.compile(r'[A-Za-z0-9+/\\]{512,}={0,2}')
TEXT_CTYPE_MARKERS = ('text/', 'json', 'xml', 'javascript', 'x-www-form-urlencoded')
MAX_LOG_CHARS = 10000


def _is_binary_ctype(ctype):
    ctype = (ctype or '').lower()
    return bool(ctype) and not any(marker in ctype for marker in TEXT_CTYPE_MARKERS)


def _json_default(value):
    """json.dumps fallback: never dump raw file content."""
    if isinstance(value, (bytes, bytearray)):
        return f"<BINARY {len(value)} bytes>"
    if hasattr(value, 'filename') and hasattr(value, 'mimetype'):
        # werkzeug FileStorage from multipart uploads
        return f"<FILE {value.filename} ({value.mimetype})>"
    return str(value)


def _dump(payload):
    """Serialize payload for the log with base64 blobs collapsed and size capped."""
    text = json.dumps(payload, indent=4, default=_json_default)
    text = BASE64_RE.sub(lambda m: f"<BASE64 {len(m.group())} chars>", text)
    if len(text) > MAX_LOG_CHARS:
        text = text[:MAX_LOG_CHARS] + f" ... <{len(text) - MAX_LOG_CHARS} more chars>"
    return text


class IrHttp(models.AbstractModel):
    _inherit = 'ir.http'

    @classmethod
    def _dispatch(cls, endpoint):
        req_id = str(uuid.uuid4())[:8]
        params = {}
        rpc_method = None
        rpc_model = None
        is_noisy = False
        
        # --- 1. PREPARE REQUEST DATA ---
        try:
            # Safe params extraction
            if hasattr(request, 'params'):
                params = request.params
            elif hasattr(request, 'dispatcher') and hasattr(request.dispatcher, 'jsonrequest'):
                params = request.dispatcher.jsonrequest
            elif hasattr(request, 'jsonrequest'):
                params = request.jsonrequest

            # Identify Method/Model
            rpc_method = params.get('method')
            rpc_model = params.get('model')
            
            # Fallback for method name
            if not rpc_method and 'kwargs' in params:
                 rpc_method = params['kwargs'].get('context', {}).get('params', {}).get('method')
            if not rpc_method:
                 rpc_method = request.httprequest.path.split('/')[-1]

            # Detect noisy requests (Methods, Static files, Images)
            # print('rpc_method *** '*10)
            # print(rpc_method)
            path = request.httprequest.path
            if (rpc_method in NOISY_METHODS or 
                '/static/' in path or 
                '/web/image' in path or 
                '/web/content' in path or 
                '/web/assets' in path or 
                '/web/bundle' in path or 
                '/webclient' in path or 
                '/onboarding' in path or 
                '/mail/thread' in path or 
                '/call_kw' in path):
                is_noisy = True

            # Get IP and User
            headers = request.httprequest.headers
            ip_addr = headers.get('X-Real-IP') or headers.get('X-Forwarded-For') or request.httprequest.remote_addr
            
            user_str = "Guest"
            try:
                if request.session and getattr(request.session, 'uid', None):
                    user_str = f"UID:{request.session.uid}"
            except Exception:
                pass

            # --- 2. LOG REQUEST ---
            if is_noisy:
                pass
                # _logger.info(f"🔵 === STRIP REQ [{req_id}] === IP:{ip_addr} | {user_str} | Path:{path} | Method:{rpc_method}")
            else:
                log_payload = {
                    "ip": ip_addr, "user": user_str, "url": request.httprequest.url,
                    "model": rpc_model, "method": rpc_method, "params": params
                }
                _logger.info("\n🔵 === FULL REQ [%s] ===\n%s", req_id, _dump(log_payload))

        except Exception as e:
            _logger.error(f"Req Log Error: {e}")

        # --- 3. EXECUTE ---
        response = super()._dispatch(endpoint)

        # --- 4. LOG RESPONSE ---
        try:
            if is_noisy:
                pass
                # _logger.info(f"🟢 === STRIP RESP [{req_id}] === Response sent (Hidden)")
            else:
                resp_body = "N/A"
                
                # Check for streaming/passthrough (FIX for "implicit sequence conversion" error)
                if getattr(response, 'direct_passthrough', False) or getattr(response, 'is_streamed', False):
                    resp_body = "<BINARY STREAM / PASSTHROUGH>"
                elif isinstance(response, (dict, list)):
                    resp_body = response
                elif hasattr(response, 'data'):
                    # Check Content-Type / Content-Disposition for files
                    ctype = response.headers.get('Content-Type', '')
                    disposition = response.headers.get('Content-Disposition', '')
                    if _is_binary_ctype(ctype) or 'attachment' in disposition:
                        resp_body = f"<BINARY FILE: {ctype}, {response.content_length} bytes>"
                    elif hasattr(response, 'is_qweb') and response.is_qweb:
                        resp_body = "<HTML RENDER>"
                    elif response.data:
                        # Try decode JSON or Text, untyped binary has no valid utf-8 or contains NUL
                        data = response.data
                        try:
                            decoded = data.decode('utf-8')
                        except UnicodeDecodeError:
                            decoded = None
                        if decoded is None or '\x00' in decoded:
                            resp_body = f"<BINARY DATA: {len(data)} bytes>"
                        else:
                            try:
                                resp_body = json.loads(decoded)
                            except ValueError:
                                resp_body = decoded[:1000] + "..." if len(decoded) > 1000 else decoded
                else:
                    resp_body = str(response)

                _logger.info("\n🟢 === FULL RESP [%s] ===\n%s\n", req_id, _dump({
                    "request_id": req_id, "body": resp_body
                }))

        except Exception as e:
            _logger.error(f"Resp Log Error: {e}")

        return response