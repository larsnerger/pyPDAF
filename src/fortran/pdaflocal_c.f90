MODULE pdaflocal_c
use iso_c_binding, only: c_int, c_double, c_bool
use PDAF
use pdaf_c_cb_interface

implicit none

contains
   SUBROUTINE c__PDAFlocal_set_indices(dim_l, map) bind(c)
      ! Dimension of local state vector
      INTEGER(c_int), INTENT(in) :: dim_l
      ! Index array for mapping between local and global state vector
      INTEGER(c_int), DIMENSION(dim_l), INTENT(in) :: map


      call PDAFlocal_set_indices(dim_l, map)

   END SUBROUTINE c__PDAFlocal_set_indices

   SUBROUTINE c__PDAFlocal_set_increment_weights(dim_l, weights) bind(c)
      ! Dimension of local state vector
      INTEGER(c_int), INTENT(in) :: dim_l
      ! Weights array
      REAL(c_double), DIMENSION(dim_l), INTENT(in) :: weights


      call PDAFlocal_set_increment_weights(dim_l, weights)

   END SUBROUTINE c__PDAFlocal_set_increment_weights

   SUBROUTINE c__PDAFlocal_clear_increment_weights() bind(c)
      call PDAFlocal_clear_increment_weights()

   END SUBROUTINE c__PDAFlocal_clear_increment_weights

   SUBROUTINE c__PDAFlocal_set_coords_p(ndomains, ncoords, coords_p) bind(c)
      ! Number of local analysis domains
      INTEGER(c_int), INTENT(in) :: ndomains
      ! Number of coordinate directions
      INTEGER(c_int), INTENT(in) :: ncoords
      ! Array of state vector coordinates (ncoords, dim_coords)
      REAL(c_double), DIMENSION(:,:), INTENT(in) :: coords_p


      call PDAFlocal_set_coords_p(ndomains, ncoords, coords_p)

   END SUBROUTINE c__PDAFlocal_set_coords_p

   SUBROUTINE c__PDAFlocal_set_n_domains(ndomains) bind(c)
      ! Number of local analysis domains
      INTEGER(c_int), INTENT(in) :: ndomains


      call PDAFlocal_set_n_domains(ndomains)

   END SUBROUTINE c__PDAFlocal_set_n_domains

   SUBROUTINE c__PDAFlocal_set_domain(dim_l, id_l_in_p, ncoords, coords_l) bind(c)
      ! Dimension of local state vector
      INTEGER(c_int), INTENT(in) :: dim_l
      ! Indices of local state vector in PE-local global state vector
      INTEGER(c_int), DIMENSION(dim_l), INTENT(in) :: id_l_in_p
      ! Number of coordinate directions
      INTEGER(c_int), INTENT(in) :: ncoords
      ! Coordinates of local analysis domain
      REAL(c_double), DIMENSION(:), INTENT(in) :: coords_l


      call PDAFlocal_set_domain(dim_l, id_l_in_p, ncoords, coords_l)

   END SUBROUTINE c__PDAFlocal_set_domain

   SUBROUTINE c__PDAFlocal_set_offset_map(dim_l, map) bind(c)
      ! Dimension of local state vector
      INTEGER(c_int), INTENT(in) :: dim_l
      ! Index offsets for mapping
      INTEGER(c_int), DIMENSION(dim_l), INTENT(in) :: map


      call PDAFlocal_set_offset_map(dim_l, map)

   END SUBROUTINE c__PDAFlocal_set_offset_map

   SUBROUTINE c__PDAFlocal_clear_offset_map() bind(c)
      call PDAFlocal_clear_offset_map()

   END SUBROUTINE c__PDAFlocal_clear_offset_map

   SUBROUTINE c__PDAFlocal_set_debug_domain(domain) bind(c)
      ! Index of local domain for which to activate debug output
      INTEGER(c_int), INTENT(in) :: domain


      call PDAFlocal_set_debug_domain(domain)

   END SUBROUTINE c__PDAFlocal_set_debug_domain

   SUBROUTINE c__PDAFlocal_init_n_domains_cb(step, n_domains_p) bind(c)
      ! Current time step
      INTEGER(c_int), INTENT(in) :: step
      ! Process-local number of analysis domains
      INTEGER(c_int), INTENT(out) :: n_domains_p


      call PDAFlocal_init_n_domains_cb(step, n_domains_p)

   END SUBROUTINE c__PDAFlocal_init_n_domains_cb

   SUBROUTINE c__PDAFlocal_init_dim_l_cb(step, domain_p, dim_l) bind(c)
      ! Current time step
      INTEGER(c_int), INTENT(in) :: step
      ! Current local analysis domain
      INTEGER(c_int), INTENT(in) :: domain_p
      ! Local state dimension
      INTEGER(c_int), INTENT(out) :: dim_l


      call PDAFlocal_init_dim_l_cb(step, domain_p, dim_l)

   END SUBROUTINE c__PDAFlocal_init_dim_l_cb
END MODULE pdaflocal_c
