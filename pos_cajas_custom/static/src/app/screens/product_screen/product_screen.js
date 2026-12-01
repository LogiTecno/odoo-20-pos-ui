/**
 * Parche de ProductScreen (point_of_sale, Odoo 20):
 * expone las variables CSS de tamaño y fuente configuradas en pos.config para que
 * se apliquen a toda la pantalla de productos (categorías y tarjetas de producto).
 */
import { patch } from "@web/core/utils/patch";
import { ProductScreen } from "@point_of_sale/app/screens/product_screen/product_screen";
import { getCajasStyleVars } from "@pos_cajas_custom/app/utils/cajas_utils";

patch(ProductScreen.prototype, {
    get cajasStyleVars() {
        return getCajasStyleVars(this.pos.config);
    },
});
