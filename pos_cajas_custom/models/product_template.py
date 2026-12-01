# -*- coding: utf-8 -*-
from odoo import api, models


class ProductTemplate(models.Model):
    """Reutiliza el campo estándar ``pos_sequence`` («Secuencia TPV»).

    point_of_sale ya define ``pos_sequence`` en product.template y lo usa al
    reordenar productos arrastrándolos en el TPV. No se crea un campo nuevo: solo
    se asegura su carga en el TPV y se hace visible en el formulario del producto.
    """
    _inherit = "product.template"

    @api.model
    def _load_pos_data_fields(self, config):
        fields_list = super()._load_pos_data_fields(config)
        if fields_list:
            fields_list = list(fields_list)
            for fname in ("pos_sequence", "name"):
                if fname not in fields_list:
                    fields_list.append(fname)
        return fields_list
