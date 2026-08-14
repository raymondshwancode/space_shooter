# assets.py
"""Loader gambar dengan cache sederhana."""

import os
import sys
import pygame
from settings import IMAGE_DIR

_cache = {}


def load_image(filename, size=None, flip_vertical=False):
    """Muat gambar dari folder assets/images.

    filename      : nama file, misal "Player.png"
    size          : tuple (lebar, tinggi) untuk menskalakan gambar
    flip_vertical : True jika gambar aslinya menghadap ke atas
                    sedangkan sprite harus menghadap ke bawah
    """
    key = (filename, size, flip_vertical)
    if key in _cache:
        return _cache[key]

    path = os.path.join(IMAGE_DIR, filename)
    if not os.path.exists(path):
        print(f"[ERROR] File gambar tidak ditemukan: {path}")
        sys.exit(1)

    image = pygame.image.load(path)
    if image.get_alpha() is None:
        image = image.convert()
    else:
        image = image.convert_alpha()
    if size is not None:
        image = pygame.transform.smoothscale(image, size)
    if flip_vertical:
        image = pygame.transform.flip(image, False, True)

    _cache[key] = image
    return image
