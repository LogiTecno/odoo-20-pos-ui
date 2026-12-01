# -*- coding: utf-8 -*-
from odoo import api, models


class PosCategory(models.Model):
    """Reutiliza el campo estándar ``sequence`` de pos.category.

    Odoo ya define ``sequence`` (entero) en pos.category, por lo que no se crea un
    campo nuevo: solo se garantiza que se carga en el TPV y se muestra en el
    formulario de la categoría (ver views/pos_category_views.xml).
    """
    _inherit = "pos.category"

    @api.model
    def _load_pos_data_fields(self, config):
        fields_list = super()._load_pos_data_fields(config)
        if fields_list:
            fields_list = list(fields_list)
            for fname in ("sequence", "name"):
                if fname not in fields_list:
                    fields_list.append(fname)
        return fields_list
