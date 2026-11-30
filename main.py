# AES-128 encryption and decryption

from sbox import build_sbox, apply_sbox
from MixColumns_ShiftRows import shift_rows, mix_columns
from key_expansion import key_expansion
from add_round_key import bytes_to_state, state_to_bytes, get_round_key, add_round_key
from inverse_sbox import inverse_sbox
from inverse_shift_rows import inverse_shift_rows
from inverse_mix_columns import inverse_mix_columns

NUM_ROUNDS = 10


def encrypt_block(plaintext, key):
    sbox = build_sbox()
    words = key_expansion(key)
    state = bytes_to_state(plaintext)

    state = add_round_key(state, get_round_key(words, 0))

    for round_num in range(1, NUM_ROUNDS):
        state = apply_sbox(state, sbox)
        state = shift_rows(state)
        state = mix_columns(state)
        state = add_round_key(state, get_round_key(words, round_num))

    # last round skips mix columns
    state = apply_sbox(state, sbox)
    state = shift_rows(state)
    state = add_round_key(state, get_round_key(words, NUM_ROUNDS))

    return state_to_bytes(state)


def decrypt_block(ciphertext, key):
    # same steps as encryption but undone in reverse, using round keys 10 to 0
    sbox = build_sbox()
    words = key_expansion(key)
    state = bytes_to_state(ciphertext)

    state = add_round_key(state, get_round_key(words, NUM_ROUNDS))

    for round_num in range(NUM_ROUNDS - 1, 0, -1):
        state = inverse_shift_rows(state)
        state = inverse_sbox(state, sbox)
        state = add_round_key(state, get_round_key(words, round_num))
        state = inverse_mix_columns(state)

    state = inverse_shift_rows(state)
    state = inverse_sbox(state, sbox)
    state = add_round_key(state, get_round_key(words, 0))

    return state_to_bytes(state)


def main():
    # test values from FIPS-197 Appendix C.1
    plaintext = bytes.fromhex("00112233445566778899AABBCCDDEEFF")
    key = bytes.fromhex("000102030405060708090A0B0C0D0E0F")
    expected_ciphertext = bytes.fromhex("69C4E0D86A7B0430D8CDB78070B4C55A")

    ciphertext = encrypt_block(plaintext, key)
    print("Ciphertext:", ciphertext.hex().upper())
    print("Matches expected:", ciphertext == expected_ciphertext)

    decrypted = decrypt_block(ciphertext, key)
    print("\nDecrypted: ", decrypted.hex().upper())
    print("Matches plaintext:", decrypted == plaintext)


if __name__ == "__main__":
    main()