/**
 * Parche de CategorySelector (point_of_sale, Odoo 20):
 *  - Ordena las categorías (alfabético por defecto o por secuencia).
 *  - Pagina las categorías en lugar de usar scroll; navegación con los botones
 *    «Anterior» / «Siguiente» de la esquina inferior derecha.
 */
import { proxy } from "@odoo/owl";
import { patch } from "@web/core/utils/patch";
import { CategorySelector } from "@point_of_sale/app/components/category_selector/category_selector";
import { sortCategories } from "@pos_cajas_custom/app/utils/cajas_utils";

patch(CategorySelector.prototype, {
    setup() {
        super.setup(...arguments);
        // Estado reactivo local: página actual del selector de categorías.
        this.cajasPager = proxy({ page: 0 });
    },

    /**
     * Odoo construye la lista de forma recursiva (raíces + hijos de la categoría
     * seleccionada). Ordenamos cada nivel antes de delegar en el método original,
     * que vuelve a llamar a este mismo método para los hijos.
     */
    getCategoriesList(list, allParents, depth) {
        const sorted = sortCategories(list, this.pos.config.cajas_category_order);
        return super.getCategoriesList(sorted, allParents, depth);
    },

    /** Categorías por página (0 = sin paginación). */
    get cajasPerPage() {
        const value = parseInt(this.pos.config.cajas_categories_per_page, 10);
        return Number.isFinite(value) && value > 0 ? value : 0;
    },

    /** Calcula la página visible; se llama una sola vez por renderizado. */
    cajasGetPagination() {
        const all = this.getCategoriesAndSub();
        const perPage = this.cajasPerPage;
        if (!perPage || all.length <= perPage) {
            return { items: all, page: 0, pageCount: 1, total: all.length };
        }
        const pageCount = Math.ceil(all.length / perPage);
        const page = Math.min(Math.max(this.cajasPager.page, 0), pageCount - 1);
        return {
            items: all.slice(page * perPage, (page + 1) * perPage),
            page,
            pageCount,
            total: all.length,
        };
    },

    /** Página siguiente; al llegar a la última vuelve a la primera. */
    cajasNextPage(pagination) {
        this.cajasPager.page = pagination.page + 1 >= pagination.pageCount ? 0 : pagination.page + 1;
    },

    /** Página anterior; desde la primera salta a la última. */
    cajasPrevPage(pagination) {
        this.cajasPager.page = pagination.page <= 0 ? pagination.pageCount - 1 : pagination.page - 1;
    },

    /**
     * Selecciona una categoría y salta a la página donde aparecen sus
     * subcategorías (Odoo las añade al final de la lista) o, si no tiene, a la
     * página donde está la propia categoría.
     */
    cajasSelectCategory(categoryId) {
        this.pos.setSelectedCategory(categoryId);
        const perPage = this.cajasPerPage;
        if (!perPage) {
            return;
        }
        const list = this.getCategoriesAndSub();
        const selected = this.pos.selectedCategory;
        let index = -1;
        if (selected) {
            const children = selected.children || selected.child_ids || [];
            const childIds = new Set([...children].map((c) => c.id));
            index = list.findIndex((c) => childIds.has(c.id));
            if (index < 0) {
                index = list.findIndex((c) => c.id === selected.id);
            }
        }
        this.cajasPager.page = index >= 0 ? Math.floor(index / perPage) : 0;
    },
});
