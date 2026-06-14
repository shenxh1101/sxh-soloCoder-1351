#!/usr/bin/env python3
import argparse
import sys
import os
from pathlib import Path

from image_similarity import ImageComparator, ReportGenerator
from image_similarity.hasher import SUPPORTED_EXTENSIONS


def parse_args():
    parser = argparse.ArgumentParser(
        description="Image Similarity Comparison Tool - Compare images in two folders using perceptual hashing",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Compare two folders using pHash with 90% threshold
  python main.py --folder1 ./photos --folder2 ./backups --threshold 90

  # Use dHash algorithm and generate HTML report
  python main.py -f1 ./dir1 -f2 ./dir2 -a dhash --report report.html

  # Find duplicates within a single folder
  python main.py --single-folder ./photos --threshold 95

  # Copy matching images to output folder
  python main.py -f1 ./a -f2 ./b --copy --output-dir ./matches

  # Move matching images and generate report
  python main.py -f1 ./a -f2 ./b --move --output-dir ./duplicates --report report.html

Algorithms:
  ahash  - Average Hash (fast, less accurate)
  dhash  - Difference Hash (fast, good for detecting resized images)
  phash  - Perceptual Hash (slower, most accurate, robust to transformations)
        """
    )

    input_group = parser.add_argument_group('Input Options')
    input_group.add_argument('--folder1', '-f1', type=str, help='First folder containing images')
    input_group.add_argument('--folder2', '-f2', type=str, help='Second folder containing images')
    input_group.add_argument('--single-folder', '-s', type=str, 
                           help='Single folder to find duplicates within (use instead of --folder1/--folder2)')

    algo_group = parser.add_argument_group('Algorithm Options')
    algo_group.add_argument('--algorithm', '-a', type=str, default='phash',
                           choices=['ahash', 'dhash', 'phash'],
                           help='Hash algorithm to use (default: phash)')
    algo_group.add_argument('--threshold', '-t', type=float, default=90.0,
                           help='Similarity threshold percentage (default: 90.0)')
    algo_group.add_argument('--hash-size', type=int, default=8,
                           help='Hash size (default: 8, higher = more detailed but slower)')

    output_group = parser.add_argument_group('Output Options')
    output_group.add_argument('--report', '-r', type=str,
                             help='Generate HTML report at specified path')
    output_group.add_argument('--output-dir', '-o', type=str,
                             help='Output directory for moved/copied images')
    output_group.add_argument('--move', action='store_true',
                             help='Move matching images to output directory')
    output_group.add_argument('--copy', action='store_true',
                             help='Copy matching images to output directory')
    output_group.add_argument('--quiet', '-q', action='store_true',
                             help='Suppress verbose output')
    output_group.add_argument('--json', type=str,
                             help='Export results as JSON to specified path')

    misc_group = parser.add_argument_group('Misc Options')
    misc_group.add_argument('--list-extensions', action='store_true',
                           help='List supported image extensions and exit')
    misc_group.add_argument('--version', action='version', version='Image Similarity Tool 1.0.0')

    args = parser.parse_args()

    if args.list_extensions:
        print("Supported image extensions:")
        for ext in sorted(SUPPORTED_EXTENSIONS):
            print(f"  {ext}")
        sys.exit(0)

    if not args.single_folder and not (args.folder1 and args.folder2):
        parser.error("Either --single-folder or both --folder1 and --folder2 must be specified")

    if args.single_folder and (args.folder1 or args.folder2):
        parser.error("--single-folder cannot be used with --folder1/--folder2")

    if (args.move or args.copy) and not args.output_dir:
        parser.error("--output-dir is required when using --move or --copy")

    if args.move and args.copy:
        parser.error("--move and --copy cannot be used together")

    if args.threshold < 0 or args.threshold > 100:
        parser.error("--threshold must be between 0 and 100")

    if args.hash_size < 4 or args.hash_size > 32:
        parser.error("--hash-size must be between 4 and 32")

    return args


def validate_folder(folder_path: str) -> None:
    if not os.path.exists(folder_path):
        print(f"Error: Folder does not exist: {folder_path}")
        sys.exit(1)
    if not os.path.isdir(folder_path):
        print(f"Error: Not a directory: {folder_path}")
        sys.exit(1)


def export_json(result, output_path: str) -> None:
    import json
    data = {
        "folder1": result.folder1,
        "folder2": result.folder2,
        "algorithm": result.algorithm,
        "threshold": result.threshold,
        "total_images1": int(result.total_images1),
        "total_images2": int(result.total_images2),
        "processed_images1": int(result.processed_images1),
        "processed_images2": int(result.processed_images2),
        "match_count": len(result.matches),
        "matches": [
            {
                "file1": m.file1,
                "file2": m.file2,
                "similarity": round(float(m.similarity), 2),
                "distance": int(m.distance),
                "file1_size": int(m.file1_size),
                "file2_size": int(m.file2_size)
            }
            for m in result.matches
        ]
    }
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"\nResults exported to: {output_path}")


def main():
    args = parse_args()

    verbose = not args.quiet

    comparator = ImageComparator(
        algorithm=args.algorithm,
        threshold=args.threshold,
        hash_size=args.hash_size
    )

    if args.single_folder:
        validate_folder(args.single_folder)
        if verbose:
            print(f"=" * 80)
            print(f"Image Similarity Tool - Single Folder Duplicate Detection")
            print(f"=" * 80)
            print(f"Folder: {args.single_folder}")
            print(f"Algorithm: {args.algorithm.upper()}")
            print(f"Threshold: {args.threshold}%")
            print(f"Hash Size: {args.hash_size}")
            print(f"=" * 80)
        result = comparator.compare_single_folder(args.single_folder, verbose=verbose)
    else:
        validate_folder(args.folder1)
        validate_folder(args.folder2)
        if verbose:
            print(f"=" * 80)
            print(f"Image Similarity Tool - Two Folder Comparison")
            print(f"=" * 80)
            print(f"Folder 1: {args.folder1}")
            print(f"Folder 2: {args.folder2}")
            print(f"Algorithm: {args.algorithm.upper()}")
            print(f"Threshold: {args.threshold}%")
            print(f"Hash Size: {args.hash_size}")
            print(f"=" * 80)
        result = comparator.compare_folders(args.folder1, args.folder2, verbose=verbose)

    if verbose:
        comparator.print_results(result)

    if args.report:
        if verbose:
            print(f"\nGenerating HTML report: {args.report}")
        report_gen = ReportGenerator()
        report_gen.generate_html(result, args.report)
        if verbose:
            print(f"Report saved to: {args.report}")

    if args.json:
        export_json(result, args.json)

    if result.matches and (args.move or args.copy):
        action = "copying" if args.copy else "moving"
        if verbose:
            print(f"\n{action.capitalize()} {len(result.matches) * 2} images to: {args.output_dir}")
        
        operations = comparator.move_matches(
            result.matches,
            args.output_dir,
            copy=args.copy
        )
        
        if verbose:
            print(f"Completed {len(operations)} file operations")
            for src, dst in operations[:10]:
                print(f"  {os.path.basename(src)} -> {os.path.basename(dst)}")
            if len(operations) > 10:
                print(f"  ... and {len(operations) - 10} more")

    if not result.matches and verbose:
        print("\nNo matching image pairs found above the threshold.")

    return 0 if result.matches else 1


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(130)
    except Exception as e:
        print(f"\nError: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
