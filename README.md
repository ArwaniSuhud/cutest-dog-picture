# Cutest Dog Picture Showdown

[![make.fun](https://img.shields.io/badge/make.fun-bounty-blue)](https://make.fun/competitions/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)

One AI-generated cute dog picture for the make.fun **Cutest Dog Picture Showdown** bounty ($2, winner takes all).

## The picture

A tiny golden retriever puppy sitting in a woven basket, soft warm light, big dark eyes looking up at the camera — a clear cute dog subject, standing on its own with no caption or overlay.

## How it works

`main.py` (Python 3.13 stdlib only, deterministic, no network) copies the bundled `dog.jpg` byte-for-byte to `$MAKEFUN_OUTPUT_DIR/entry.png` and self-verifies the output gate before exiting:

- file: PNG or JPEG, whole image, max 1 MiB (1,048,576 bytes)
- dimensions: max 1024 x 1024 pixels

Final image: `dog.jpg`, 1024 x 683 px, 139,081 bytes (JPEG).

## Run

```sh
MAKEFUN_OUTPUT_DIR=/output python3 main.py
```

## License

MIT
