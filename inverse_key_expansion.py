from sbox import build_sbox

def inverse_key_expansion(key):
# this inverse function reverts the expanded key back to its original key

    sbox = build_sbox()

    rcon = [
        0x01, 0x02, 0x04, 0x08, 0x10,
        0x20, 0x40, 0x80, 0x1B, 0x36
    ]

    words = [[0, 0, 0, 0] for _ in range(44)]
    words[40:44] = [list(key[i:i + 4]) for i in range(0, 16, 4)]

    for i in range(43, 3, -1):
        temp = words[i - 1].copy()

        if i % 4 == 0:
            # RotWord
            temp = temp[1:] + temp[:1]

            # SubWord
            temp = [sbox[b >> 4][b & 0x0F] for b in temp]

            #Rcon
            temp[0] = temp[0] ^ rcon[i // 4 - 1]

        new_word = [
            a ^ b for a, b in zip(words[i], temp)
        ]

        words[i - 4] = new_word

    return words
