# -*- coding: utf-8 -*-
from odoo import api, models


class PosSession(models.Model):
    _inherit = "pos.session"

    @api.model
    def _load_pos_data_models(self, config):
        models_list = super()._load_pos_data_models(config)
        if "pos.ticket.template" not in models_list:
            # Antes de ir.ui.view para que las relaciones de pos.config estén disponibles.
            index = models_list.index("ir.ui.view") if "ir.ui.view" in models_list else len(models_list)
            models_list = list(models_list)
            models_list.insert(index, "pos.ticket.template")
        return models_list
