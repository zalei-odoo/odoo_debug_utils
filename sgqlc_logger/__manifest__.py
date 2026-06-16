# Copyright 2025 Zalei
# License LGPL-3.0 or later (http://www.gnu.org/licenses/lgpl).

{
    'name': 'SGQLC Logger',
    'summary': 'Low-level GraphQL request logging via monkey patching',
    'version': '1.0.0',
    'category': 'Technical/System',
    'author': 'Zalei',
    'website': 'https://github.com/zalei-odoo',
    'license': 'LGPL-3',
    'external_dependencies': {
        'python': ['sgqlc'],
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
