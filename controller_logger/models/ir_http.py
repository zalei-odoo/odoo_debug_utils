import logging, json
from odoo import models
from odoo.http import request

_logger = logging.getLogger(__name__)

class IrHttp(models.AbstractModel):
    _inherit = 'ir.http'

    @classmethod
    def _dispatch(cls, endpoint):
        try:
            req = request.httprequest
            raw = req.get_data() # Cached safe access to raw body

            # Parse body for logging (JSON or raw string fallback)
            try:
                body_log = json.loads(raw)
            except:
                body_log = str(raw)[:1000]

            # Generate cURL command for Postman import
            headers = "".join([f" -H '{k}: {v}'" for k, v in req.headers.items()])
            # Escape single quotes for bash compatibility
            body_arg = ""
            if raw:
                safe_body = raw.decode('utf-8', 'replace').replace("'", "'\\''")
                body_arg = f" -d '{safe_body}'"
            
            curl_cmd = f"curl -X {req.method} '{req.url}'{headers}{body_arg}"

            log_data = {
                "method": req.method,
                "url": req.url,
                "type": req.headers.get('Content-Type'),
                "body": body_log,
                "params": getattr(request, 'params', {}), # Odoo 17+ parsed params
            }

            _logger.info(
                "\n=== INCOMING REQUEST ===\n%s\n--- CURL ---\n%s\n", 
                json.dumps(log_data, indent=4, default=str), 
                curl_cmd
            )
        except Exception as e:
            _logger.error(f"Request logging failed: {e}")

        return super()._dispatch(endpoint)
