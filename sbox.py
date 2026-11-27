def true_mod(a, b, verbose=False):
    # returns (q, r) where a = b*q + r and 0 <= r < |b|
    if b == 0:
        return None

    q = a // b
    r = a - b * q

    # fix negative remainder (only happens when b < 0)
    if r < 0:
        r += abs(b)
        q = (a - r) // b

    if verbose:
        print(f"equation: {a} = {b}*{q} + {r}")
    return q, r


# NOTE: Not used in the S-box, but could be helpful for other parts
def ext_gcd(a, b, verbose=False):
    # extended euclidean algorithm on ints, returns (d, s, t) where a*s + b*t = d
    if not isinstance(a, int) or not isinstance(b, int):
        raise TypeError("Inputs must be integers")

    # make sure the first number is the larger one
    is_swapped = abs(a) < abs(b)

    # work with positive values only
    a_curr, b_curr = abs(a), abs(b)
    if is_swapped:
        a_curr, b_curr = b_curr, a_curr

    # coefficients for the first and second number
    x0, x1 = 1, 0
    y0, y1 = 0, 1

    if verbose:
        print(f"Starting Extended Euclidean Algorithm for a = {a}, b = {b}")
        if is_swapped:
            print("(Note: inputs were swapped internally because |a| < |b|)")
        print("-" * 50)

    step = 1
    while b_curr != 0:
        q, r = true_mod(a_curr, b_curr, verbose)

        if verbose:
            print(f"Step {step}: {a_curr} = {q} * ({b_curr}) + {r}  (q = {q}, r = {r})")

        # shift values down for next step
        a_curr, b_curr = b_curr, r

        # update coefficients
        x0, x1 = x1, x0 - q * x1
        y0, y1 = y1, y0 - q * y1

        step += 1

    d = a_curr

    # undo the swap so s goes with a and t goes with b
    s, t = (y0, x0) if is_swapped else (x0, y0)

    # flip signs if the original inputs were negative
    if a < 0:
        s = -s
    if b < 0:
        t = -t

    if verbose:
        print("-" * 50)
        print(f"Result: gcd = {d}, s = {s}, t = ({t})")
        print(f"Bezout's Identity: ({a})*({s}) + ({b})*({t}) = {d}")

    return d, s, t


def get_degree(a_x):
    # degree of polynomial (bit i = coefficient of x^i), -1 if a_x is 0
    degree = -1

    while a_x != 0:
        degree += 1
        a_x >>= 1

    return degree


def divmod_galois(a_x, m_x):
    # polynomial long division over GF(2), returns (quotient, remainder)
    if m_x == 0:
        raise ZeroDivisionError("m_x must be nonzero")

    quotient = 0
    result = a_x

    while get_degree(result) >= get_degree(m_x):
        diff = get_degree(result) - get_degree(m_x)
        quotient |= 1 << diff  # add x^diff to the quotient
        result ^= m_x << diff  # subtract (XOR) shifted m_x

    return quotient, result


def multiply_galois(a_x, b_x, m_x):
    # multiply a_x * b_x over GF(2), then reduce mod m_x
    index = 0
    result = 0

    while b_x != 0:
        # if lowest bit of b_x is 1, add shifted a_x
        if b_x & 1:
            result ^= a_x << index
        b_x >>= 1
        index += 1

    # only need the remainder
    _, remainder = divmod_galois(result, m_x)
    return remainder


def mult_inverse(a_x, m_x=0x11B, verbose=False):
    # multiplicative inverse of a_x mod m_x using polynomial extended euclid
    # same as ext_gcd but divide -> divmod_galois, multiply -> multiply_galois, subtract -> XOR
    # AES says the inverse of 0 is 0
    if a_x == 0:
        return 0

    # m_x always has the higher degree so it goes first
    a_curr, b_curr = m_x, a_x

    # only need the coefficient of a_x
    s0, s1 = 0, 1

    if verbose:
        print(f"Starting polynomial xGCD for a = {a_x:#04x}, m = {m_x:#05x}")
        print("-" * 50)

    step = 1
    while b_curr != 0:
        q, r = divmod_galois(a_curr, b_curr)

        if verbose:
            print(f"Step {step}: {a_curr:#x} = {q:#x} * ({b_curr:#x}) + {r:#x}")

        # shift values down for next step
        a_curr, b_curr = b_curr, r

        # s_next = s0 - q*s1, but subtract is XOR here
        s0, s1 = s1, s0 ^ multiply_galois(q, s1, m_x)

        step += 1

    # gcd has to be 1 for an inverse to exist
    if a_curr != 1:
        raise ValueError(f"{a_x:#x} has no inverse mod {m_x:#x}")

    if verbose:
        print("-" * 50)
        print(f"Result: inverse of {a_x:#04x} = {s0:#04x}")

    return s0


def affine_transform(b, c=0x63):
    # AES affine transform on one byte
    # b'_i = b_i ^ b_(i+4) ^ b_(i+5) ^ b_(i+6) ^ b_(i+7) ^ c_i (indices wrap mod 8)
    result = 0

    for i in range(8):
        # XOR the 5 input bits and the constant bit for output bit i
        bit = ((b >> i) & 1) \
            ^ ((b >> ((i + 4) % 8)) & 1) \
            ^ ((b >> ((i + 5) % 8)) & 1) \
            ^ ((b >> ((i + 6) % 8)) & 1) \
            ^ ((b >> ((i + 7) % 8)) & 1) \
            ^ ((c >> i) & 1)

        # put the bit in position i
        result |= bit << i

    return result


def build_inverse_table():
    # returns 16x16 int array of the multiplicative inverse of each byte
    rows, cols = 16, 16

    inverse_table = [[0 for _ in range(cols)] for _ in range(rows)]

    for x in range(rows):
        for y in range(cols):
            # row = high nibble, col = low nibble: x=5, y=3 -> 0x53
            byte = (x << 4) | y
            byte_inv = mult_inverse(byte)
            inverse_table[x][y] = byte_inv

    return inverse_table


def build_sbox():
    # returns 16x16 int array (AES S-box)
    inverse_table = build_inverse_table()

    rows, cols = 16, 16
    sbox = [[0 for _ in range(cols)] for _ in range(rows)]

    # run affine transform on every inverse
    for x in range(rows):
        for y in range(cols):
            byte_inv = inverse_table[x][y]
            byte_transform = affine_transform(byte_inv)
            sbox[x][y] = byte_transform

    return sbox


def apply_sbox(old_state, sbox):
    # Sub Bytes: takes a 4x4 state and the 16x16 sbox, returns a new 4x4 state
    rows, cols = 4, 4
    new_state = [[0 for _ in range(cols)] for _ in range(rows)]

    for x in range(rows):
        for y in range(cols):
            byte = old_state[x][y]

            # high nibble = sbox row, low nibble = sbox col
            sbox_row = byte >> 4
            sbox_col = byte & 0x0F

            sub_byte = sbox[sbox_row][sbox_col]

            new_state[x][y] = sub_byte

    return new_state


def print_table(table):
    # prints a 2D table as 2-digit hex
    for row in table:
        print(" ".join(f"{b:02X}" for b in row))


def main():
    # test state from the AES spec example (FIPS-197, Appendix B)
    state = [
        [0x19, 0xA0, 0x9A, 0xE9],
        [0x3D, 0xF4, 0xC6, 0xF8],
        [0xE3, 0xE2, 0x8D, 0x48],
        [0xBE, 0x2B, 0x2A, 0x08],
    ]
    print("Starting state:")
    print_table(state)

    sbox = build_sbox()
    print("\nS-box:")
    print_table(sbox)

    new_state = apply_sbox(state, sbox)
    print("\nState after Sub Bytes:")
    print_table(new_state)

    # expected from the spec:
    # D4 E0 B8 1E
    # 27 BF B4 41
    # 11 98 5D 52
    # AE F1 E5 30


if __name__ == "__main__":
    main()
