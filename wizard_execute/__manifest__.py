# Copyright 2025 Zalei
# License LGPL-3.0 or later (http://www.gnu.org/licenses/lgpl).

{
    'name': 'Execute Wizard',
    'summary': 'Generic wizard execution tool and helper',
    'version': '1.0.0',
    'category': 'Technical/System',
    'author': 'Zalei',
    'website': 'https://github.com/zalei-odoo',
    'license': 'LGPL-3',
    'depends': [
        'base',
    ],
    'data': [
        'security/wizard_execute_groups.xml',
        'security/ir.model.access.csv',
        'wizard/wizard.xml',
    ],
    'demo': [],
    'images': ['static/description/icon.png'],
    'installable': True,
    'auto_install': False,
    'application': True,
}
