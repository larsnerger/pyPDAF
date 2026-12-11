from pyPDAF.cfi_binding cimport CFI_cdesc_t
cdef extern void c__pdaflocal_set_indices(int* dim_l,
    int* map) noexcept nogil;

cdef extern void c__pdaflocal_set_increment_weights(int* dim_l,
    double* weights) noexcept nogil;

cdef extern void c__pdaflocal_clear_increment_weights() noexcept nogil;

cdef extern void c__pdaflocal_set_coords_p(int* ndomains, int* ncoords,
    CFI_cdesc_t* coords_p) noexcept nogil;

cdef extern void c__pdaflocal_set_n_domains(int* ndomains) noexcept nogil;

cdef extern void c__pdaflocal_set_domain(int* dim_l, int* id_l_in_p,
    int* ncoords, CFI_cdesc_t* coords_l) noexcept nogil;

cdef extern void c__pdaflocal_set_offset_map(int* dim_l,
    int* map) noexcept nogil;

cdef extern void c__pdaflocal_clear_offset_map() noexcept nogil;

cdef extern void c__pdaflocal_set_debug_domain(int* domain) noexcept nogil;

cdef extern void c__pdaflocal_init_n_domains_cb(int* step,
    int* n_domains_p) noexcept nogil;

cdef extern void c__pdaflocal_init_dim_l_cb(int* step, int* domain_p,
    int* dim_l) noexcept nogil;

