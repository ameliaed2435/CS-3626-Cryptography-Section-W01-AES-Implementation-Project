from sbox import multiply_galois
from MixColumns_ShiftRows import aes_modulus

inverse_mix_columns_matrix = [
    [0x0E, 0x0B, 0x0D, 0x09],
    [0x09, 0x0E, 0x0B, 0x0D],
    [0x0D, 0x09, 0x0E, 0x0B],
    [0x0B, 0x0D, 0x09, 0x0E],
]

def inverse_mix_columns(state, m_x=aes_modulus):
# this inverse function reverts the columns back to their original state
    rows, cols = 4, 4
    new_state = [[0 for _ in range(cols)] for _ in range(rows)]

    for c in range(cols):
        for r in range(rows):
            byte_sum = 0
            for k in range(rows):
                product = multiply_galois(inverse_mix_columns_matrix[r][k], 
                state[k][c], m_x)

                byte_sum = byte_sum ^ product
            new_state[r][c] = byte_sum

    return new_state
