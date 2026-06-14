import os
import shutil
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass, field
from pathlib import Path
import imagehash
from .hasher import ImageHasher, SUPPORTED_EXTENSIONS


@dataclass
class MatchResult:
    file1: str
    file2: str
    similarity: float
    hash_algo: str
    distance: int
    file1_size: int = 0
    file2_size: int = 0


@dataclass
class ComparisonResult:
    folder1: str
    folder2: str
    algorithm: str
    threshold: float
    matches: List[MatchResult] = field(default_factory=list)
    total_images1: int = 0
    total_images2: int = 0
    processed_images1: int = 0
    processed_images2: int = 0


class ImageComparator:
    def __init__(self, algorithm: str = 'phash', threshold: float = 90.0, hash_size: int = 8):
        self.hasher = ImageHasher(hash_size=hash_size)
        self.algorithm = algorithm
        self.threshold = threshold
        self.hash_size = hash_size

    def scan_folder(self, folder_path: str) -> List[str]:
        image_files = []
        for root, _, files in os.walk(folder_path):
            for file in files:
                ext = os.path.splitext(file)[1].lower()
                if ext in SUPPORTED_EXTENSIONS:
                    image_files.append(os.path.join(root, file))
        return sorted(image_files)

    def compute_folder_hashes(self, folder_path: str, verbose: bool = False) -> Tuple[Dict[str, imagehash.ImageHash], int, int]:
        image_files = self.scan_folder(folder_path)
        total = len(image_files)
        hashes = {}
        processed = 0
        
        for i, img_path in enumerate(image_files, 1):
            if verbose:
                print(f"  Processing [{i}/{total}]: {os.path.basename(img_path)}")
            img_hash = self.hasher.compute_hash(img_path, self.algorithm)
            if img_hash is not None:
                hashes[img_path] = img_hash
                processed += 1
        
        return hashes, total, processed

    def compare_folders(self, folder1: str, folder2: str, verbose: bool = False) -> ComparisonResult:
        if verbose:
            print(f"\nScanning folder 1: {folder1}")
        hashes1, total1, processed1 = self.compute_folder_hashes(folder1, verbose)
        
        if verbose:
            print(f"\nScanning folder 2: {folder2}")
        hashes2, total2, processed2 = self.compute_folder_hashes(folder2, verbose)

        result = ComparisonResult(
            folder1=folder1,
            folder2=folder2,
            algorithm=self.algorithm,
            threshold=self.threshold,
            total_images1=total1,
            total_images2=total2,
            processed_images1=processed1,
            processed_images2=processed2
        )

        if verbose:
            print(f"\nComparing {len(hashes1)} images with {len(hashes2)} images...")
        
        matches = []
        total_pairs = len(hashes1) * len(hashes2)
        current_pair = 0

        for path1, hash1 in hashes1.items():
            for path2, hash2 in hashes2.items():
                current_pair += 1
                if verbose and current_pair % 1000 == 0:
                    print(f"  Compared {current_pair}/{total_pairs} pairs...")
                
                similarity = ImageHasher.similarity_percentage(hash1, hash2)
                if similarity >= self.threshold:
                    distance = int(ImageHasher.hamming_distance(hash1, hash2))
                    match = MatchResult(
                        file1=path1,
                        file2=path2,
                        similarity=float(similarity),
                        hash_algo=self.algorithm,
                        distance=distance,
                        file1_size=int(os.path.getsize(path1)),
                        file2_size=int(os.path.getsize(path2))
                    )
                    matches.append(match)

        matches.sort(key=lambda m: m.similarity, reverse=True)
        result.matches = matches
        
        return result

    def compare_single_folder(self, folder: str, verbose: bool = False) -> ComparisonResult:
        if verbose:
            print(f"\nScanning folder: {folder}")
        hashes, total, processed = self.compute_folder_hashes(folder, verbose)

        result = ComparisonResult(
            folder1=folder,
            folder2=folder,
            algorithm=self.algorithm,
            threshold=self.threshold,
            total_images1=total,
            total_images2=total,
            processed_images1=processed,
            processed_images2=processed
        )

        if verbose:
            print(f"\nComparing {len(hashes)} images internally...")
        
        matches = []
        hash_list = list(hashes.items())
        total_pairs = len(hash_list) * (len(hash_list) - 1) // 2
        current_pair = 0

        for i in range(len(hash_list)):
            path1, hash1 = hash_list[i]
            for j in range(i + 1, len(hash_list)):
                path2, hash2 = hash_list[j]
                current_pair += 1
                if verbose and current_pair % 1000 == 0:
                    print(f"  Compared {current_pair}/{total_pairs} pairs...")
                
                similarity = ImageHasher.similarity_percentage(hash1, hash2)
                if similarity >= self.threshold:
                    distance = int(ImageHasher.hamming_distance(hash1, hash2))
                    match = MatchResult(
                        file1=path1,
                        file2=path2,
                        similarity=float(similarity),
                        hash_algo=self.algorithm,
                        distance=distance,
                        file1_size=int(os.path.getsize(path1)),
                        file2_size=int(os.path.getsize(path2))
                    )
                    matches.append(match)

        matches.sort(key=lambda m: m.similarity, reverse=True)
        result.matches = matches
        
        return result

    def move_matches(self, matches: List[MatchResult], output_folder: str, copy: bool = False) -> List[Tuple[str, str]]:
        Path(output_folder).mkdir(parents=True, exist_ok=True)
        operations = []

        for i, match in enumerate(matches, 1):
            for j, src_path in enumerate([match.file1, match.file2], 1):
                if not os.path.exists(src_path):
                    continue
                src_name = os.path.basename(src_path)
                dst_name = f"match_{i}_{j}_{src_name}"
                dst_path = os.path.join(output_folder, dst_name)
                
                counter = 1
                while os.path.exists(dst_path):
                    name, ext = os.path.splitext(dst_name)
                    dst_name = f"{name}_{counter}{ext}"
                    dst_path = os.path.join(output_folder, dst_name)
                    counter += 1

                try:
                    if copy:
                        shutil.copy2(src_path, dst_path)
                    else:
                        shutil.move(src_path, dst_path)
                    operations.append((src_path, dst_path))
                except Exception as e:
                    print(f"Warning: Could not {'copy' if copy else 'move'} {src_path}: {e}")

        return operations

    def print_results(self, result: ComparisonResult):
        print("\n" + "=" * 80)
        print("IMAGE SIMILARITY COMPARISON RESULTS")
        print("=" * 80)
        print(f"Algorithm: {result.algorithm.upper()}")
        print(f"Threshold: {result.threshold}%")
        print(f"\nFolder 1: {result.folder1}")
        print(f"  Total images: {result.total_images1}, Processed: {result.processed_images1}")
        print(f"Folder 2: {result.folder2}")
        print(f"  Total images: {result.total_images2}, Processed: {result.processed_images2}")
        print(f"\nFound {len(result.matches)} matching pairs above {result.threshold}% similarity")
        print("-" * 80)

        if result.matches:
            for i, match in enumerate(result.matches, 1):
                print(f"\n{i}. Similarity: {match.similarity:.2f}% (Distance: {match.distance})")
                print(f"   {match.file1}")
                print(f"   {match.file2}")
        else:
            print("\nNo matching image pairs found.")

        print("\n" + "=" * 80)
