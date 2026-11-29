# Mix Columns and Shift Rows - Amelia Dodson

from sbox import multiply_galois, print_table #import helper methods from sbox

aes_modulus = 0x11B # polynomial for AES GF(2^8): x^8 + x^4 + x^3 + x + 1

mix_columns_matrix = [ # matrix used in mix columns
    [0x02, 0x03, 0x01, 0x01],
    [0x01, 0x02, 0x03, 0x01],
    [0x01, 0x01, 0x02, 0x03],
    [0x03, 0x01, 0x01, 0x02],
]


def shift_rows(state):
    # Shift rows
    # shifts every row (i) of state matrix to the left by i positions
    rows, cols = 4, 4 # sets 4x4
    new_state = [[0 for _ in range(cols)] for _ in range(rows)]

    for r in range(rows):
        for c in range(cols): 
            # column index mod 4 to shift row (r) by r bytes
            new_state[r][c] = state[r][(c + r) % cols]

    return new_state


def mix_columns(state, m_x=aes_modulus):
    # Mix columns
    # multiplies every column of state by mix_columns_matrix over GF(2^8)
    rows, cols = 4, 4 # sets 4x4
    new_state = [[0 for _ in range(cols)] for _ in range(rows)]

    for c in range(cols): # column by column
        for r in range(rows):
            byte_sum = 0
            for k in range(rows):
                # multiply entry by state byte over GF(2^8) and XOR byte sum with the product
                product = multiply_galois(mix_columns_matrix[r][k], state[k][c], m_x)
                byte_sum ^= product
            new_state[r][c] = byte_sum

    return new_state


def main():
    # test state from AES example state after SubBytes
    state_after_subbytes = [
        [0xD4, 0xE0, 0xB8, 0x1E],
        [0x27, 0xBF, 0xB4, 0x41],
        [0x11, 0x98, 0x5D, 0x52],
        [0xAE, 0xF1, 0xE5, 0x30],
    ]

    print("State after SubBytes:") 
    print_table(state_after_subbytes)

    shifted_state = shift_rows(state_after_subbytes)
    print("\nState after ShiftRows:")
    print_table(shifted_state) # compare this to expected output for shift rows
    # expected from the spec:
    # D4 E0 B8 1E
    # BF B4 41 27
    # 5D 52 11 98
    # 30 AE F1 E5

    mixed_state = mix_columns(shifted_state)
    print("\nState after MixColumns:")
    print_table(mixed_state) # compare this to expected output for mix columns
    # expected from the spec:
    # 04 E0 48 28
    # 66 CB F8 06
    # 81 19 D3 26
    # E5 9A 7A 4C


if __name__ == "__main__":
    main()