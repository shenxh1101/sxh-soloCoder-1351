# Image Similarity Tool

一个用于比较两个文件夹中图片相似度的命令行工具，基于感知哈希算法（Perceptual Hashing）。

## 功能特性

- 🔍 **多种哈希算法**: 支持 aHash（平均哈希）、dHash（差异哈希）、pHash（感知哈希）
- 📊 **相似度检测**: 找出超过指定阈值的相似图片对，显示相似度百分比
- 🖼️ **HTML 报告**: 生成美观的 HTML 报告，并排展示相似图片对比
- 📁 **文件操作**: 支持移动或复制匹配的图片到单独文件夹
- 📐 **分辨率无关**: 自动处理不同分辨率的图片
- 💻 **命令行界面**: 丰富的命令行参数，支持静默模式和 JSON 导出
- 🔄 **单文件夹模式**: 在单个文件夹内查找重复图片

## 安装

### 环境要求

- Python 3.8+

### 安装依赖

```bash
pip install -r requirements.txt
```

依赖包：
- `Pillow` - 图像处理
- `imagehash` - 感知哈希算法
- `numpy` - 数值计算

## 快速开始

### 1. 比较两个文件夹

```bash
# 使用默认的 pHash 算法，90% 阈值
python main.py --folder1 ./folder_a --folder2 ./folder_b

# 使用 dHash 算法，95% 阈值
python main.py -f1 ./photos -f2 ./backups -a dhash -t 95
```

### 2. 生成 HTML 报告

```bash
python main.py -f1 ./dir1 -f2 ./dir2 --report similarity_report.html
```

### 3. 查找单个文件夹内的重复图片

```bash
python main.py --single-folder ./photos --threshold 95
```

### 4. 复制匹配的图片到输出文件夹

```bash
python main.py -f1 ./a -f2 ./b --copy --output-dir ./matches
```

### 5. 移动匹配的图片（从原位置移除）

```bash
python main.py -f1 ./a -f2 ./b --move --output-dir ./duplicates
```

### 6. 完整示例：比较、生成报告、复制文件

```bash
python main.py \
  --folder1 ./original \
  --folder2 ./compressed \
  --algorithm phash \
  --threshold 90 \
  --report report.html \
  --copy \
  --output-dir ./similar_images \
  --json results.json
```

## 算法说明

| 算法 | 速度 | 准确性 | 适用场景 |
|------|------|--------|----------|
| **aHash** | ⭐⭐⭐⭐⭐ 最快 | ⭐⭐ 较低 | 快速粗筛、完全相同图片检测 |
| **dHash** | ⭐⭐⭐⭐ 快 | ⭐⭐⭐ 中等 | 检测缩放后的相似图片、不同分辨率 |
| **pHash** | ⭐⭐ 较慢 | ⭐⭐⭐⭐⭐ 最高 | 检测旋转、压缩、编辑后的相似图片 |

### 算法原理

- **aHash (Average Hash)**: 将图片缩放到 8x8，转换为灰度，计算平均值，比较每个像素与平均值的大小。
- **dHash (Difference Hash)**: 类似 aHash，但比较相邻像素的差异，对亮度变化更鲁棒。
- **pHash (Perceptual Hash)**: 使用离散余弦变换（DCT），在频域提取特征，对各种变换都具有鲁棒性。

## 命令行参数

### 输入选项

| 参数 | 说明 |
|------|------|
| `--folder1, -f1` | 第一个图片文件夹 |
| `--folder2, -f2` | 第二个图片文件夹 |
| `--single-folder, -s` | 单个文件夹（查找内部重复） |

### 算法选项

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--algorithm, -a` | `phash` | 哈希算法：`ahash`, `dhash`, `phash` |
| `--threshold, -t` | `90.0` | 相似度阈值百分比 (0-100) |
| `--hash-size` | `8` | 哈希大小 (4-32)，越大越精确但越慢 |

### 输出选项

| 参数 | 说明 |
|------|------|
| `--report, -r` | 生成 HTML 报告的路径 |
| `--output-dir, -o` | 移动/复制图片的输出目录 |
| `--move` | 移动匹配的图片到输出目录 |
| `--copy` | 复制匹配的图片到输出目录 |
| `--json` | 导出结果为 JSON 文件 |
| `--quiet, -q` | 静默模式，减少输出 |

### 其他选项

| 参数 | 说明 |
|------|------|
| `--list-extensions` | 列出支持的图片格式 |
| `--version` | 显示版本号 |
| `--help` | 显示帮助信息 |

## 支持的图片格式

- `.jpg`, `.jpeg` - JPEG 格式
- `.png` - PNG 格式
- `.bmp` - BMP 格式
- `.gif` - GIF 格式
- `.webp` - WebP 格式
- `.tiff` - TIFF 格式

## 项目结构

```
.
├── main.py                    # 命令行入口
├── requirements.txt           # 依赖列表
├── README.md                  # 本文档
└── image_similarity/          # 核心模块
    ├── __init__.py           # 模块初始化
    ├── hasher.py             # 哈希算法实现
    ├── comparator.py         # 图片比较逻辑
    └── report.py             # HTML 报告生成
```

## 模块说明

### hasher.py - [ImageHasher](file:///d:/code/TraeProjects/1351/image_similarity/hasher.py)

图片哈希计算核心类，负责：
- 图片预处理（格式转换）
- 三种哈希算法的计算
- 汉明距离和相似度计算

### comparator.py - [ImageComparator](file:///d:/code/TraeProjects/1351/image_similarity/comparator.py)

图片比较器，负责：
- 文件夹扫描
- 批量哈希计算
- 相似度比较
- 结果排序
- 文件移动/复制操作

### report.py - [ReportGenerator](file:///d:/code/TraeProjects/1351/image_similarity/report.py)

HTML 报告生成器，负责：
- 缩略图生成和 Base64 编码
- 响应式 HTML 页面生成
- 相似度颜色标识

## 使用示例

### 查找重复图片并清理

```bash
# 1. 先查找重复，生成报告查看
python main.py -s ./photos -t 95 --report duplicates.html

# 2. 确认无误后，移动重复图片到待删目录
python main.py -s ./photos -t 95 --move --output-dir ./to_delete
```

### 比较原始图片和压缩版本

```bash
python main.py \
  -f1 ./original_photos \
  -f2 ./compressed_photos \
  -a phash \
  -t 92 \
  --report compression_comparison.html
```

### 批量处理多个文件夹

```bash
# 使用不同的算法进行多次比较
for algo in ahash dhash phash; do
  python main.py \
    -f1 ./folder1 \
    -f2 ./folder2 \
    -a $algo \
    --report report_${algo}.html
done
```

## 退出码

| 码值 | 说明 |
|------|------|
| `0` | 找到匹配的图片对 |
| `1` | 未找到匹配的图片对 |
| `130` | 用户中断 (Ctrl+C) |
| 其他 | 发生错误 |

## 性能建议

1. **图片数量大时**: 使用 `dhash` 或 `ahash` 获得更快速度
2. **追求准确性**: 使用 `phash` 算法
3. **阈值设置**: 
   - 98-100%: 几乎完全相同
   - 95-98%: 非常相似（压缩/缩放）
   - 90-95%: 相似（轻微编辑）
   - 80-90%: 可能相关

## 常见问题

**Q: 为什么有些图片没有被处理？**
A: 工具会跳过无法读取或损坏的图片，并在控制台显示警告。

**Q: 如何处理大量图片？**
A: 建议先使用较低的 `hash-size`（如 4 或 6）进行快速筛选，然后再用更高精度确认。

**Q: HTML 报告中的图片无法显示？**
A: 报告使用 Base64 内嵌图片，如果图片已被移动或删除，将显示"Image not available"。

## License

MIT License
