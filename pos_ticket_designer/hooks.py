# -*- coding: utf-8 -*-
"""Hooks de instalación / desinstalación de pos_ticket_designer."""

TEMPLATE_KEY_PREFIX = "pos_ticket_designer.ticket_template_"


def post_init_hook(env):
    """Asigna las plantillas por defecto a los TPV existentes al instalar el módulo."""
    configs = env["pos.config"].with_context(active_test=False).search([])
    configs._ptd_assign_default_templates()


def uninstall_hook(env):
    """Elimina las vistas QWeb generadas (no tienen xmlid y quedarían huérfanas)."""
    views = env["ir.ui.view"].sudo().with_context(active_test=False).search(
        [("key", "=like", TEMPLATE_KEY_PREFIX + "%")])
    views.unlink()
