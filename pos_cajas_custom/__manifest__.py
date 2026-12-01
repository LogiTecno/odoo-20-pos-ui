# -*- coding: utf-8 -*-
{
    "name": "TPV Cajas - Personalización del Punto de Venta",
    "version": "20.0.1.0.0",
    "category": "Sales/Point of Sale",
    "summary": "Paginación de categorías con botón Siguiente, tamaño de botones, "
               "fuentes personalizables y ordenación alfabética o por secuencia en el TPV.",
    "description": """
Personalización del Punto de Venta (Odoo 20)
=============================================

* Sustituye el scroll del selector de categorías por paginación con botones
  «Anterior» / «Siguiente» en la esquina inferior derecha.
* Número de categorías por página configurable por TPV.
* Tamaño configurable de los botones de categoría y de producto.
* Fuente (familia y tamaño) configurable por separado para categorías y artículos.
* Ordenación alfabética (por defecto) o por secuencia manual (1, 2, 3...)
  para categorías y productos, con desempate por nombre.
""",
    "author": "LogiTecno",
    "website": "https://github.com/LogiTecno/odoo-pos-cajas",
    "license": "LGPL-3",
    "depends": ["point_of_sale"],
    "data": [
        "views/pos_config_views.xml",
        "views/res_config_settings_views.xml",
        "views/pos_category_views.xml",
        "views/product_template_views.xml",
    ],
    "assets": {
        "point_of_sale._assets_pos": [
            "pos_cajas_custom/static/src/**/*",
        ],
    },
    "installable": True,
    "application": False,
    "auto_install": False,
}
