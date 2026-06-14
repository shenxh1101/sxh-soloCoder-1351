import os
from typing import Optional, Dict, List
from PIL import Image
import imagehash
import numpy as np


SUPPORTED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp', '.tiff'}


class ImageHasher:
    def __init__(self, hash_size: int = 8):
        self.hash_size = hash_size

    def compute_hash(self, image_path: str, algorithm: str = 'phash') -> Optional[imagehash.ImageHash]:
        if not self._is_image_file(image_path):
            return None
        try:
            with Image.open(image_path) as img:
                img = self._preprocess_image(img)
                if algorithm == 'ahash':
                    return imagehash.average_hash(img, hash_size=self.hash_size)
                elif algorithm == 'dhash':
                    return imagehash.dhash(img, hash_size=self.hash_size)
                elif algorithm == 'phash':
                    return imagehash.phash(img, hash_size=self.hash_size)
                else:
                    raise ValueError(f"Unsupported algorithm: {algorithm}")
        except Exception as e:
            print(f"Warning: Could not process {image_path}: {e}")
            return None

    def compute_multiple_hashes(self, image_path: str, algorithms: List[str]) -> Optional[Dict[str, imagehash.ImageHash]]:
        if not self._is_image_file(image_path):
            return None
        try:
            with Image.open(image_path) as img:
                img = self._preprocess_image(img)
                hashes = {}
                for algo in algorithms:
                    if algo == 'ahash':
                        hashes[algo] = imagehash.average_hash(img, hash_size=self.hash_size)
                    elif algo == 'dhash':
                        hashes[algo] = imagehash.dhash(img, hash_size=self.hash_size)
                    elif algo == 'phash':
                        hashes[algo] = imagehash.phash(img, hash_size=self.hash_size)
                return hashes
        except Exception as e:
            print(f"Warning: Could not process {image_path}: {e}")
            return None

    def _preprocess_image(self, img: Image.Image) -> Image.Image:
        if img.mode not in ('L', 'RGB'):
            img = img.convert('RGB')
        return img

    def _is_image_file(self, filepath: str) -> bool:
        ext = os.path.splitext(filepath)[1].lower()
        return ext in SUPPORTED_EXTENSIONS

    @staticmethod
    def hamming_distance(hash1: imagehash.ImageHash, hash2: imagehash.ImageHash) -> int:
        return hash1 - hash2

    @staticmethod
    def similarity_percentage(hash1: imagehash.ImageHash, hash2: imagehash.ImageHash) -> float:
        if hash1 is None or hash2 is None:
            return 0.0
        distance = hash1 - hash2
        if isinstance(hash1.hash, np.ndarray):
            total_bits = hash1.hash.size
        elif hasattr(hash1.hash, '__len__'):
            total_bits = len(hash1.hash) * len(hash1.hash[0]) if hasattr(hash1.hash[0], '__len__') else len(hash1.hash)
        else:
            total_bits = 64
        similarity = (1 - distance / total_bits) * 100
        return max(0.0, min(100.0, similarity))
