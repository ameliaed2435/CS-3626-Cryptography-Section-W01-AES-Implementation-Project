# Add Round Key

from key_expansion import key_expansion
from sbox import print_table


def bytes_to_state(block):
    # turns 16 bytes into a 4x4 state, filled column by column (AES order)
    if len(block) != 16:
        raise ValueError("Block must be 16 bytes")

    return [[block[r + 4 * c] for c in range(4)] for r in range(4)]


def state_to_bytes(state):
    # turns a 4x4 state back into 16 bytes, read column by column
    return bytes(state[r][c] for c in range(4) for r in range(4))


def get_round_key(words, round_num):
    # returns the 4x4 round key for a round (0-10)
    # word w[4*round + c] becomes column c of the round key
    round_words = words[4 * round_num:4 * round_num + 4]

    return [[round_words[c][r] for c in range(4)] for r in range(4)]


def add_round_key(state, round_key):
    # XOR every byte of the state with the matching byte of the round key
    rows, cols = 4, 4
    new_state = [[0 for _ in range(cols)] for _ in range(rows)]

    for r in range(rows):
        for c in range(cols):
            new_state[r][c] = state[r][c] ^ round_key[r][c]

    return new_state


def main():
    # test values from the AES spec example (FIPS-197, Appendix B)
    plaintext = bytes.fromhex("3243F6A8885A308D313198A2E0370734")
    key = bytes.fromhex("2B7E151628AED2A6ABF7158809CF4F3C")

    state = bytes_to_state(plaintext)
    print("Input state:")
    print_table(state)

    words = key_expansion(key)
    round_key = get_round_key(words, 0)
    print("\nRound 0 key:")
    print_table(round_key)

    new_state = add_round_key(state, round_key)
    print("\nState after AddRoundKey:")
    print_table(new_state)
    # expected from the spec (same as the starting state in sbox.py):
    # 19 A0 9A E9
    # 3D F4 C6 F8
    # E3 E2 8D 48
    # BE 2B 2A 08

    # XOR is its own inverse, so applying the same key again undoes it
    print("\nUndo works:", add_round_key(new_state, round_key) == state)


if __name__ == "__main__":
    main()