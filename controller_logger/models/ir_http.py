import logging
import json
import uuid
from odoo import models
from odoo.http import request

_logger = logging.getLogger("CONTROLLER LOG")

class IrHttp(models.AbstractModel):
    _inherit = 'ir.http'

    @classmethod
    def _dispatch(cls, endpoint):
        req_id = str(uuid.uuid4())[:8]
        # 1. LOG Request
        try:
            params = {}
            if hasattr(request, 'params'):
                params = request.params
            elif hasattr(request, 'dispatcher') and hasattr(request.dispatcher, 'jsonrequest'):
                params = request.dispatcher.jsonrequest
            elif hasattr(request, 'jsonrequest'):
                params = request.jsonrequest
            
            _logger.info("\n🔵 === CONTROLLER REQUEST [%s] ===\n%s", req_id, json.dumps({
                "url": request.httprequest.url,
                "method": request.httprequest.method,
                "params": params
            }, indent=4, default=str))
        except Exception as e:
            _logger.error(f"Req Log Error: {e}")

        # 2. EXEC
        response = super()._dispatch(endpoint)

        # 3. LOG Response
        try:
            resp_body = "N/A"

            if isinstance(response, (dict, list)):
                resp_body = response
            elif hasattr(response, 'data'):
                if hasattr(response, 'is_qweb') and response.is_qweb:
                    resp_body = "<HTML Page>"
                elif response.data:
                    try:
                        resp_body = json.loads(response.data)
                    except:
                        resp_body = response.data.decode('utf-8')[:500] + "..."
            else:
                resp_body = str(response)

            _logger.info("\n🟢 === CONTROLLER RESPONSE [%s] ===\n%s\n", req_id, json.dumps({
                "request_id": req_id,
                "body": resp_body
            }, indent=4, default=str))

        except Exception as e:
            _logger.error(f"Resp Log Error: {e}")

        return response