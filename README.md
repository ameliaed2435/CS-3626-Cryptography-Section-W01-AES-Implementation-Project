# **How to run our AES function:**

## 1. Encrypt (also prints key generation)

Runs main.py to encrypt message "Hello from Group 7! This is our AES-128 demo." with key and store as encrypted.txt

```Shell
python main.py "0123456787654321" input.txt encrypted.txt
```

## 2. Decrypt

Runs main.py with "-d" arg to enable decryption mode with identical key and store deciphered plaintext in recovered.txt

```Shell
python main.py -d "0123456787654321" encrypted.txt recovered.txt
```

## 3. Check Results

Compares input.txt and recovered.txt for differences, if there are none then the AES function worked as intended

```Shell
cmp input.txt recovered.txt && echo "Files match"
cat recovered.txt
```
