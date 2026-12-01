# **How to run our AES function:**

# 1. Encrypt (also prints key generation)

```Shell
python main.py "0123456787654321" input.txt encrypted.txt
```

# 2. Decrypt

```Shell
python main.py -d "0123456787654321" encrypted.txt recovered.txt
```

# 3. Check Results (prints nothing if the files are identical)

```Shell
cmp input.txt recovered.txt && echo "Files match"
cat recovered.txt
```
