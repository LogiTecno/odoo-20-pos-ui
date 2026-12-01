/**
 * Parche de PosStore (point_of_sale, Odoo 20): ordenación de productos.
 *  - "alpha" (por defecto): favoritos primero y después por nombre.
 *  - "sequence": favoritos primero, después por «Secuencia TPV» (pos_sequence)
 *    y, a igual secuencia, por nombre (comportamiento estándar de Odoo).
 * Durante una búsqueda se mantiene el orden por relevancia de Odoo.
 */
import { patch } from "@web/core/utils/patch";
import { PosStore } from "@point_of_sale/app/services/pos_store";
import { compareByMode } from "@pos_cajas_custom/app/utils/cajas_utils";

patch(PosStore.prototype, {
    orderProductBySequenceAndFav(products) {
        const isSearchByWord = (this.searchProductWord || "").trim() !== "";
        if (isSearchByWord) {
            return super.orderProductBySequenceAndFav(...arguments);
        }
        const mode = this.config?.cajas_product_order || "alpha";
        return products.sort(
            (a, b) =>
                (b.is_favorite ? 1 : 0) - (a.is_favorite ? 1 : 0) ||
                compareByMode(a, b, mode, "pos_sequence")
        );
    },
});
