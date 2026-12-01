/**
 * Parche de PosTicketPrinterPlugin (point_of_sale, Odoo 20).
 *
 * Odoo 20 imprime el ticket así: renderiza la plantilla QWeb
 * "point_of_sale.pos_order_receipt" (convertida a OWL) en un iframe, lo rasteriza
 * a imagen (html-to-image) y la envía a la impresora ESC/POS (o window.print).
 * Sustituimos solo el nombre de plantilla por la elegida en el TPV; el resto del
 * flujo (iframe, tamaño según impresora, rasterizado, reintentos) es el estándar.
 * Si la plantilla personalizada no existe o falla, se usa la estándar.
 */
import { patch } from "@web/core/utils/patch";
import { PosTicketPrinterPlugin } from "@point_of_sale/app/plugins/pos_ticket_printer_plugin";

const ORDER_RECEIPT_TEMPLATE = "point_of_sale.pos_order_receipt";

patch(PosTicketPrinterPlugin.prototype, {
    async generateIframe(template, data) {
        const customKey = data?.extra_data?.ptd_template_key;
        if (template === ORDER_RECEIPT_TEMPLATE && customKey) {
            try {
                const iframe = await super.generateIframe(customKey, data);
                const doc = iframe.contentDocument || iframe.contentWindow?.document;
                if (doc?.getElementById("pos-receipt")) {
                    return iframe;
                }
                console.warn(
                    `pos_ticket_designer: la plantilla ${customKey} no contiene #pos-receipt; se usa el ticket estándar.`
                );
            } catch (error) {
                console.error(
                    `pos_ticket_designer: error al renderizar ${customKey}; se usa el ticket estándar.`,
                    error
                );
            }
        }
        return super.generateIframe(...arguments);
    },
});
