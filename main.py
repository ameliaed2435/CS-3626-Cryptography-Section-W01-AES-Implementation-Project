# AES-128 file encryption and decryption
# usage:
#   encrypt: python main.py "0123456787654321" input.txt output.txt
#   decrypt: python main.py -d "0123456787654321" input.txt output.txt

import sys

from sbox import build_sbox, apply_sbox
from MixColumns_ShiftRows import shift_rows, mix_columns
from key_expansion import key_expansion, print_round_keys
from add_round_key import bytes_to_state, state_to_bytes, get_round_key, add_round_key
from inverse_sbox import inverse_sbox
from inverse_shift_rows import inverse_shift_rows
from inverse_mix_columns import inverse_mix_columns

NUM_ROUNDS = 10
BLOCK_SIZE = 16


def make_key(key_text):
    # project spec: pad short keys with spaces
    key = key_text.encode("utf-8")
    if len(key) > BLOCK_SIZE:
        raise ValueError("Key must be 16 bytes or less")
    return key.ljust(BLOCK_SIZE, b" ")


def pad(data):
    # PKCS#7: add N bytes of value N so the length is a multiple of 16
    # (always adds at least 1 byte so unpad knows what to remove)
    n = BLOCK_SIZE - len(data) % BLOCK_SIZE
    return data + bytes([n] * n)


def unpad(data):
    n = data[-1]
    if n < 1 or n > BLOCK_SIZE or data[-n:] != bytes([n] * n):
        raise ValueError("Bad padding - wrong key or file wasn't encrypted with this program")
    return data[:-n]


def encrypt_block(block, words, sbox):
    state = bytes_to_state(block)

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


def decrypt_block(block, words, sbox):
    # same steps as encryption but undone in reverse, using round keys 10 to 0
    state = bytes_to_state(block)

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


def encrypt(data, key):
    sbox = build_sbox()
    words = key_expansion(key)
    data = pad(data)

    # each 16-byte block is encrypted on its own (ECB mode)
    result = b""
    for i in range(0, len(data), BLOCK_SIZE):
        result += encrypt_block(data[i:i + BLOCK_SIZE], words, sbox)
    return result


def decrypt(data, key):
    if len(data) == 0 or len(data) % BLOCK_SIZE != 0:
        raise ValueError("Encrypted file size must be a multiple of 16 bytes")

    sbox = build_sbox()
    words = key_expansion(key)

    result = b""
    for i in range(0, len(data), BLOCK_SIZE):
        result += decrypt_block(data[i:i + BLOCK_SIZE], words, sbox)
    return unpad(result)


def main():
    args = sys.argv[1:]
    decrypt_mode = len(args) > 0 and args[0] == "-d"
    if decrypt_mode:
        args = args[1:]

    if len(args) != 3:
        print('Usage: python main.py [-d] "key" input_file output_file')
        sys.exit(1)

    key_text, input_file, output_file = args
    key = make_key(key_text)

    # read and write in binary mode since ciphertext isn't readable text
    with open(input_file, "rb") as f:
        data = f.read()

    print("Round keys:")
    print_round_keys(key_expansion(key))

    if decrypt_mode:
        result = decrypt(data, key)
        print("\nCiphertext: ", data.hex().upper())
        print("Recovertext:", result.hex().upper())
    else:
        result = encrypt(data, key)
        print("\nPlaintext: ", data.hex().upper())
        print("Ciphertext:", result.hex().upper())

    with open(output_file, "wb") as f:
        f.write(result)

    print(f"\nSaved to {output_file}")


if __name__ == "__main__":
    main()