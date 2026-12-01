# -*- coding: utf-8 -*-
{
    "name": "TPV - Diseñador de plantillas de ticket",
    "version": "20.0.1.1.0",
    "category": "Sales/Point of Sale",
    "summary": "Plantillas QWeb editables para pre-ticket, factura simplificada y "
               "factura completa en el TPV (impresión ESC/POS incluida).",
    "description": """
Diseñador de plantillas de ticket para el TPV de Odoo 20
========================================================

* Modelo «Plantilla de ticket TPV» (pos.ticket.template) con contenido QWeb editable.
* Tres tipos: pre-ticket / pro forma, factura simplificada y factura completa.
* Plantillas por defecto adaptadas a los requisitos básicos españoles.
* Selección de la plantilla de cada tipo en los ajustes de cada TPV.
* Se renderiza con el mismo motor que el ticket estándar de Odoo 20 (plantillas
  QWeb del servidor convertidas a OWL en el TPV), por lo que la impresión por
  impresora de tickets ESC/POS (rasterizado a imagen) sigue funcionando.
* Si no hay plantilla seleccionada o la plantilla falla, se usa el ticket estándar.
* Compatible de forma opcional con l10n_es_pos (factura simplificada / límite).
""",
    "author": "LogiTecno",
    "website": "https://github.com/LogiTecno/udu-20-pos-ui",
    "license": "LGPL-3",
    "depends": ["point_of_sale"],
    "data": [
        "security/ir.model.access.csv",
        "data/pos_ticket_template_data.xml",
        "data/pos_ticket_template_simplified_2_data.xml",
        "data/pos_ticket_template_simplified_3_data.xml",
        "data/pos_ticket_template_simplified_retailforce_data.xml",
        "data/pos_ticket_template_upgrade.xml",
        "views/pos_ticket_template_views.xml",
        "views/res_config_settings_views.xml",
    ],
    "assets": {
        "point_of_sale._assets_pos": [
            "pos_ticket_designer/static/src/**/*",
        ],
    },
    "post_init_hook": "post_init_hook",
    "uninstall_hook": "uninstall_hook",
    "installable": True,
    "application": False,
    "auto_install": False,
}
