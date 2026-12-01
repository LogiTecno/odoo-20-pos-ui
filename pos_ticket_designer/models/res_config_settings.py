# -*- coding: utf-8 -*-
from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    pos_ptd_pre_ticket_template_id = fields.Many2one(
        related="pos_config_id.ptd_pre_ticket_template_id", readonly=False)
    pos_ptd_simplified_template_id = fields.Many2one(
        related="pos_config_id.ptd_simplified_template_id", readonly=False)
    pos_ptd_full_template_id = fields.Many2one(
        related="pos_config_id.ptd_full_template_id", readonly=False)
    pos_ptd_simplified_invoice_limit = fields.Float(
        related="pos_config_id.ptd_simplified_invoice_limit", readonly=False)
    pos_ptd_full_if_partner_vat = fields.Boolean(
        related="pos_config_id.ptd_full_if_partner_vat", readonly=False)
    pos_ptd_show_logo = fields.Boolean(
        related="pos_config_id.ptd_show_logo", readonly=False)
    pos_ptd_ticket_logo = fields.Image(
        related="pos_config_id.ptd_ticket_logo", readonly=False)
