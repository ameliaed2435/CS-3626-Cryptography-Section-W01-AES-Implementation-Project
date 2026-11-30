from sbox import apply_sbox

def inverse_sbox(old_state, sbox):
# this inverse function reverses the S-box substitutions back to their original state
    rows, cols = 16, 16
    inverse_table = [[0 for _ in range(cols)] for _ in range(rows)]

    for x in range(rows):
        for y in range(cols):
            byte = sbox[x][y]

            sbox_row = byte // 16
            sbox_col = byte % 16
            original_byte = x * 16 + y

            inverse_table[sbox_row][sbox_col] = original_byte

    return apply_sbox(old_state, inverse_table)
