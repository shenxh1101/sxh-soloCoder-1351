#!/usr/bin/env python3
import os
from PIL import Image, ImageDraw, ImageFont
import shutil


def create_test_images():
    base_dir = "test_images"
    folder1 = os.path.join(base_dir, "folder1")
    folder2 = os.path.join(base_dir, "folder2")

    if os.path.exists(base_dir):
        shutil.rmtree(base_dir)

    os.makedirs(folder1, exist_ok=True)
    os.makedirs(folder2, exist_ok=True)

    print("Creating test images...")

    img1 = Image.new('RGB', (800, 600), color='skyblue')
    draw1 = ImageDraw.Draw(img1)
    draw1.rectangle([100, 100, 300, 300], fill='white', outline='black', width=3)
    draw1.ellipse([500, 200, 700, 400], fill='yellow', outline='orange', width=3)
    img1.save(os.path.join(folder1, "image1_original.jpg"), quality=95)
    print(f"  Created: {os.path.join(folder1, 'image1_original.jpg')}")

    img1_copy = img1.copy()
    img1_copy.save(os.path.join(folder2, "image1_copy.jpg"), quality=85)
    print(f"  Created: {os.path.join(folder2, 'image1_copy.jpg')}")

    img1_resized = img1.resize((400, 300))
    img1_resized.save(os.path.join(folder2, "image1_resized.jpg"), quality=90)
    print(f"  Created: {os.path.join(folder2, 'image1_resized.jpg')}")

    img1_modified = img1.copy()
    draw_mod = ImageDraw.Draw(img1_modified)
    draw_mod.rectangle([350, 350, 450, 450], fill='red')
    img1_modified.save(os.path.join(folder2, "image1_modified.jpg"), quality=95)
    print(f"  Created: {os.path.join(folder2, 'image1_modified.jpg')}")

    img2 = Image.new('RGB', (600, 800), color='lightgreen')
    draw2 = ImageDraw.Draw(img2)
    for i in range(0, 600, 50):
        draw2.line([(i, 0), (i, 800)], fill='darkgreen', width=2)
    for j in range(0, 800, 50):
        draw2.line([(0, j), (600, j)], fill='darkgreen', width=2)
    img2.save(os.path.join(folder1, "image2_grid.png"))
    print(f"  Created: {os.path.join(folder1, 'image2_grid.png')}")

    img2_similar = img2.copy()
    draw2s = ImageDraw.Draw(img2_similar)
    draw2s.rectangle([200, 200, 400, 600], fill='white', outline='red', width=5)
    img2_similar.save(os.path.join(folder2, "image2_with_box.png"))
    print(f"  Created: {os.path.join(folder2, 'image2_with_box.png')}")

    img3 = Image.new('RGB', (500, 500), color='coral')
    draw3 = ImageDraw.Draw(img3)
    for i in range(5):
        for j in range(5):
            color = (255 - i * 40, 100 + j * 30, 150)
            draw3.rectangle([i * 100, j * 100, (i + 1) * 100, (j + 1) * 100], fill=color)
    img3.save(os.path.join(folder1, "image3_pattern.bmp"))
    print(f"  Created: {os.path.join(folder1, 'image3_pattern.bmp')}")

    img3_compressed = img3.copy()
    img3_compressed.save(os.path.join(folder2, "image3_compressed.jpg"), quality=50)
    print(f"  Created: {os.path.join(folder2, 'image3_compressed.jpg')}")

    img4 = Image.new('RGB', (1000, 1000), color='white')
    draw4 = ImageDraw.Draw(img4)
    for i in range(200):
        x1 = 500 + i * 2
        y1 = 100
        x2 = 100 + i * 2
        y2 = 900
        draw4.line([(x1, y1), (x2, y2)], fill=(i, 255 - i, 128), width=1)
    img4.save(os.path.join(folder1, "image4_art.png"))
    print(f"  Created: {os.path.join(folder1, 'image4_art.png')}")

    img5 = Image.new('RGB', (700, 700), color='purple')
    draw5 = ImageDraw.Draw(img5)
    draw5.pieslice([100, 100, 600, 600], 0, 270, fill='pink', outline='white', width=5)
    img5.save(os.path.join(folder2, "image5_unique.jpg"))
    print(f"  Created: {os.path.join(folder2, 'image5_unique.jpg')}")

    img6 = Image.new('RGB', (300, 300), color='gray')
    draw6 = ImageDraw.Draw(img6)
    draw6.text((50, 130), "Unique Text", fill='white')
    img6.save(os.path.join(folder1, "image6_text.png"))
    print(f"  Created: {os.path.join(folder1, 'image6_text.png')}")

    print(f"\nTest images created in: {base_dir}")
    print(f"  Folder 1: {folder1} ({len(os.listdir(folder1))} images)")
    print(f"  Folder 2: {folder2} ({len(os.listdir(folder2))} images)")
    print("\nExpected matches:")
    print("  - image1_original.jpg <-> image1_copy.jpg (exact copy, ~100%)")
    print("  - image1_original.jpg <-> image1_resized.jpg (resized, ~95%+)")
    print("  - image1_original.jpg <-> image1_modified.jpg (slightly modified, ~90%+)")
    print("  - image2_grid.png <-> image2_with_box.png (with overlay, ~85-90%)")
    print("  - image3_pattern.bmp <-> image3_compressed.jpg (compressed, ~95%+)")

    return folder1, folder2


if __name__ == '__main__':
    create_test_images()
