import logging
from odoo import models, fields

_logger = logging.getLogger(__name__)


class WizardExec(models.Model):
    _name = "wizard.exec"
    _description = "Wizard to exec python-code for Odoo"

    command_text = fields.Text(string="Command to execute")

    def exec_command(self):
        exec(self.command_text)
        _logger.info('Execution is Done!!!')
