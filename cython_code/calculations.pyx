# calculations.pyx
cimport cython

@cython.boundscheck(False)  # Disable bounds checking for performance
@cython.wraparound(False)   # Disable negative index wrapping
def calculate_total_price(double[:] prices, int[:] quantities):
    cdef double total = 0
    cdef int i
    for i in range(len(prices)):
        total += prices[i] * quantities[i]
    return total
