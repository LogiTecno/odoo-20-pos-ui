# -*- coding: utf-8 -*-
from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    """Expone los ajustes del módulo en Ajustes > Punto de venta (por TPV)."""
    _inherit = "res.config.settings"

    pos_cajas_categories_per_page = fields.Integer(
        related="pos_config_id.cajas_categories_per_page", readonly=False)
    pos_cajas_category_button_size = fields.Selection(
        related="pos_config_id.cajas_category_button_size", readonly=False)
    pos_cajas_category_button_width = fields.Integer(
        related="pos_config_id.cajas_category_button_width", readonly=False)
    pos_cajas_category_button_height = fields.Integer(
        related="pos_config_id.cajas_category_button_height", readonly=False)
    pos_cajas_product_button_size = fields.Selection(
        related="pos_config_id.cajas_product_button_size", readonly=False)
    pos_cajas_product_button_width = fields.Integer(
        related="pos_config_id.cajas_product_button_width", readonly=False)
    pos_cajas_product_button_height = fields.Integer(
        related="pos_config_id.cajas_product_button_height", readonly=False)
    pos_cajas_category_font_family = fields.Selection(
        related="pos_config_id.cajas_category_font_family", readonly=False)
    pos_cajas_category_font_custom = fields.Char(
        related="pos_config_id.cajas_category_font_custom", readonly=False)
    pos_cajas_category_font_size = fields.Integer(
        related="pos_config_id.cajas_category_font_size", readonly=False)
    pos_cajas_product_font_family = fields.Selection(
        related="pos_config_id.cajas_product_font_family", readonly=False)
    pos_cajas_product_font_custom = fields.Char(
        related="pos_config_id.cajas_product_font_custom", readonly=False)
    pos_cajas_product_font_size = fields.Integer(
        related="pos_config_id.cajas_product_font_size", readonly=False)
    pos_cajas_category_order = fields.Selection(
        related="pos_config_id.cajas_category_order", readonly=False)
    pos_cajas_product_order = fields.Selection(
        related="pos_config_id.cajas_product_order", readonly=False)
