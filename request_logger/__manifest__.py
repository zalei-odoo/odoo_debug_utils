# Copyright 2025 Zalei
# License LGPL-3.0 or later (http://www.gnu.org/licenses/lgpl).

{
    'name': 'Request Logger',
    'summary': 'Low-level HTTP request logging via monkey patching',
    'version': '1.0.0',
    'category': 'Technical/System',
    'author': 'Zalei',
    'website': 'https://github.com/zalei-odoo',
    'license': 'LGPL-3',
    'external_dependencies': {
        'python': ['requests'],
    },
    'depends': [
        'base',
    ],
    'data': [],
    'demo': [],
    'images': ['static/description/icon.png'],
    'installable': True,
    'auto_install': False,
    'application': False,
}
