# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

# Tamaños predefinidos de botón (los valores en px se aplican en el frontend).
BUTTON_SIZES = [
    ("small", "Pequeño"),
    ("normal", "Normal (estándar de Odoo)"),
    ("large", "Grande"),
    ("xlarge", "Muy grande"),
    ("custom", "Personalizado (px)"),
]

# Familias tipográficas disponibles. "custom" permite escribir cualquier familia CSS.
FONT_FAMILIES = [
    ("default", "Por defecto del TPV"),
    ("arial", "Arial"),
    ("helvetica", "Helvetica"),
    ("verdana", "Verdana"),
    ("tahoma", "Tahoma"),
    ("trebuchet", "Trebuchet MS"),
    ("georgia", "Georgia"),
    ("times", "Times New Roman"),
    ("courier", "Courier New"),
    ("roboto", "Roboto"),
    ("system", "Fuente del sistema"),
    ("custom", "Personalizada"),
]

SORT_MODES = [
    ("alpha", "Alfabético"),
    ("sequence", "Por secuencia (1, 2, 3...)"),
]

# Campos del módulo que deben llegar al frontend del TPV.
CAJAS_POS_CONFIG_FIELDS = [
    "cajas_categories_per_page",
    "cajas_category_button_size",
    "cajas_category_button_width",
    "cajas_category_button_height",
    "cajas_product_button_size",
    "cajas_product_button_width",
    "cajas_product_button_height",
    "cajas_category_font_family",
    "cajas_category_font_custom",
    "cajas_category_font_size",
    "cajas_product_font_family",
    "cajas_product_font_custom",
    "cajas_product_font_size",
    "cajas_category_order",
    "cajas_product_order",
]


class PosConfig(models.Model):
    _inherit = "pos.config"

    # --- 1) Paginación del selector de categorías ---
    cajas_categories_per_page = fields.Integer(
        string="Categorías por página",
        default=12,
        help="Número de botones de categoría que se muestran en cada página del TPV. "
             "El botón «Siguiente» permite pasar a la página siguiente. "
             "0 = mostrar todas las categorías sin paginar.",
    )

    # --- 2) Tamaño de botones ---
    cajas_category_button_size = fields.Selection(
        BUTTON_SIZES, string="Tamaño botones de categoría", default="normal", required=True,
    )
    cajas_category_button_width = fields.Integer(
        string="Ancho botón categoría (px)", default=115,
        help="Solo se usa con tamaño «Personalizado». Ancho mínimo de cada botón en píxeles.",
    )
    cajas_category_button_height = fields.Integer(
        string="Alto botón categoría (px)", default=64,
        help="Solo se usa con tamaño «Personalizado». Alto de cada botón en píxeles.",
    )
    cajas_product_button_size = fields.Selection(
        BUTTON_SIZES, string="Tamaño botones de producto", default="normal", required=True,
    )
    cajas_product_button_width = fields.Integer(
        string="Ancho botón producto (px)", default=160,
        help="Solo se usa con tamaño «Personalizado». Ancho mínimo de cada tarjeta de producto.",
    )
    cajas_product_button_height = fields.Integer(
        string="Alto botón producto (px)", default=96,
        help="Solo se usa con tamaño «Personalizado». Alto mínimo de cada tarjeta de producto.",
    )

    # --- 3) Fuentes ---
    cajas_category_font_family = fields.Selection(
        FONT_FAMILIES, string="Fuente de categorías", default="default", required=True,
    )
    cajas_category_font_custom = fields.Char(
        string="Fuente personalizada de categorías",
        help="Familia CSS, p. ej.: 'Open Sans', sans-serif. Solo con fuente «Personalizada».",
    )
    cajas_category_font_size = fields.Integer(
        string="Tamaño de letra de categorías (px)", default=0,
        help="0 = tamaño por defecto del TPV.",
    )
    cajas_product_font_family = fields.Selection(
        FONT_FAMILIES, string="Fuente de artículos", default="default", required=True,
    )
    cajas_product_font_custom = fields.Char(
        string="Fuente personalizada de artículos",
        help="Familia CSS, p. ej.: 'Open Sans', sans-serif. Solo con fuente «Personalizada».",
    )
    cajas_product_font_size = fields.Integer(
        string="Tamaño de letra de artículos (px)", default=0,
        help="0 = tamaño por defecto del TPV.",
    )

    # --- 4) Ordenación ---
    cajas_category_order = fields.Selection(
        SORT_MODES, string="Orden de categorías", default="alpha", required=True,
        help="Alfabético: por nombre. Por secuencia: según el campo «Secuencia» de la "
             "categoría (1, 2, 3...); a igual secuencia, por nombre.",
    )
    cajas_product_order = fields.Selection(
        SORT_MODES, string="Orden de productos", default="alpha", required=True,
        help="Alfabético: por nombre. Por secuencia: según el campo «Secuencia TPV» del "
             "producto (1, 2, 3...); a igual secuencia, por nombre. "
             "Los favoritos se muestran siempre primero, como en Odoo estándar.",
    )

    @api.constrains(
        "cajas_categories_per_page",
        "cajas_category_button_width", "cajas_category_button_height",
        "cajas_product_button_width", "cajas_product_button_height",
        "cajas_category_font_size", "cajas_product_font_size",
    )
    def _check_cajas_values(self):
        for config in self:
            if config.cajas_categories_per_page < 0:
                raise ValidationError(_("El número de categorías por página no puede ser negativo."))
            for value in (
                config.cajas_category_button_width, config.cajas_category_button_height,
                config.cajas_product_button_width, config.cajas_product_button_height,
            ):
                if value < 0 or value > 1000:
                    raise ValidationError(_("Las dimensiones de los botones deben estar entre 0 y 1000 px."))
            for value in (config.cajas_category_font_size, config.cajas_product_font_size):
                if value and not 6 <= value <= 96:
                    raise ValidationError(_("El tamaño de letra debe ser 0 (por defecto) o estar entre 6 y 96 px."))

    @api.model
    def _load_pos_data_fields(self, config):
        """Asegura que los campos del módulo se cargan en el TPV.

        En Odoo 20 pos.config devuelve una lista vacía (= todos los campos). Solo
        añadimos los nuestros si algún otro módulo ha restringido la lista, para no
        convertir «todos» en «solo estos».
        """
        fields_list = super()._load_pos_data_fields(config)
        if fields_list:
            fields_list = list(fields_list) + [
                f for f in CAJAS_POS_CONFIG_FIELDS if f not in fields_list
            ]
        return fields_list
