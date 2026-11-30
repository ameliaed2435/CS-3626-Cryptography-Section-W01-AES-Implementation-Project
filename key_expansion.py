from sbox import build_sbox

def key_expansion(key):
    # AES-128 requires a 16-byte key
    if len(key) != 16:
        raise ValueError("Key must be 16 bytes")

    sbox = build_sbox()

    # Round constants for the 10 AES rounds
    rcon = [
        0x01, 0x02, 0x04, 0x08, 0x10,
        0x20, 0x40, 0x80, 0x1B, 0x36
    ]

    # Split the original key into four words
    words = [list(key[i:i + 4]) for i in range(0, 16, 4)]

    # Generate words W4 through W43
    for i in range(4, 44):
        temp = words[i - 1].copy()

        if i % 4 == 0:
            # RotWord
            temp = temp[1:] + temp[:1]

            # SubWord using the S-box
            temp = [sbox[b >> 4][b & 0x0F] for b in temp]

            # Apply the round constant
            temp[0] ^= rcon[i // 4 - 1]

        # XOR with the word four positions earlier
        new_word = [
            a ^ b for a, b in zip(words[i - 4], temp)
        ]

        words.append(new_word)

    return words


def print_round_keys(words):
    for r in range(11):
        print(f"Round {r}: ", end="")

        for word in words[r * 4:r * 4 + 4]:
            print("".join(f"{b:02X}" for b in word), end=" ")

        print()


def main():
    # Standard AES-128 test key
    key = bytes.fromhex("000102030405060708090A0B0C0D0E0F")

    words = key_expansion(key)
    print_round_keys(words)


if __name__ == "__main__":
    main()