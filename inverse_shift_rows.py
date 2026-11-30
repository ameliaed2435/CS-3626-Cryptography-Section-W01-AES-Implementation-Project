def inverse_shift_rows(state):
    # this inverse function shifts the rows back to their original state
    rows, cols = 4, 4
    new_state = [[0 for _ in range(cols)] for _ in range(rows)]

    for r in range(rows):
        for c in range(cols):
            new_state[r][(c + r) % cols] = state[r][c]

    return new_state
