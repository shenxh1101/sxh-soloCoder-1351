import os
import base64
import html
from typing import List
from pathlib import Path
from datetime import datetime
from PIL import Image
from .comparator import ComparisonResult, MatchResult


class ReportGenerator:
    def __init__(self, thumbnail_size: int = 300):
        self.thumbnail_size = thumbnail_size

    def _image_to_base64(self, image_path: str, max_size: int = None) -> str:
        if not os.path.exists(image_path):
            return ""
        try:
            size = max_size or self.thumbnail_size
            with Image.open(image_path) as img:
                img.thumbnail((size, size))
                if img.mode not in ('L', 'RGB'):
                    img = img.convert('RGB')
                import io
                buffer = io.BytesIO()
                img.save(buffer, format='JPEG', quality=85)
                encoded = base64.b64encode(buffer.getvalue()).decode('utf-8')
                return f"data:image/jpeg;base64,{encoded}"
        except Exception as e:
            print(f"Warning: Could not encode {image_path}: {e}")
            return ""

    def _format_file_size(self, size_bytes: int) -> str:
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        else:
            return f"{size_bytes / (1024 * 1024):.1f} MB"

    def _get_similarity_color(self, similarity: float) -> str:
        if similarity >= 98:
            return "#22c55e"
        elif similarity >= 95:
            return "#84cc16"
        elif similarity >= 90:
            return "#eab308"
        elif similarity >= 80:
            return "#f97316"
        else:
            return "#ef4444"

    def generate_html(self, result: ComparisonResult, output_path: str) -> str:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        html_content = self._generate_html_content(result)

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)

        return output_path

    def _generate_html_content(self, result: ComparisonResult) -> str:
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        matches_html = ""
        for i, match in enumerate(result.matches, 1):
            matches_html += self._generate_match_card(match, i)

        if not result.matches:
            matches_html = """
            <div class="no-matches">
                <svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <circle cx="11" cy="11" r="8"></circle>
                    <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
                    <line x1="8" y1="11" x2="14" y2="11"></line>
                </svg>
                <h3>No matching images found</h3>
                <p>No image pairs exceeded the {threshold}% similarity threshold.</p>
            </div>
            """.format(threshold=result.threshold)

        return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Image Similarity Report</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}

        .container {{
            max-width: 1400px;
            margin: 0 auto;
        }}

        .header {{
            background: white;
            border-radius: 16px;
            padding: 32px;
            margin-bottom: 24px;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
        }}

        .header h1 {{
            font-size: 28px;
            color: #1f2937;
            margin-bottom: 16px;
            display: flex;
            align-items: center;
            gap: 12px;
        }}

        .header h1 svg {{
            color: #667eea;
        }}

        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 16px;
            margin-top: 20px;
        }}

        .stat-card {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 12px;
        }}

        .stat-card.secondary {{
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        }}

        .stat-card.success {{
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        }}

        .stat-card.warning {{
            background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
        }}

        .stat-label {{
            font-size: 14px;
            opacity: 0.9;
            margin-bottom: 8px;
        }}

        .stat-value {{
            font-size: 32px;
            font-weight: 700;
        }}

        .info-section {{
            background: white;
            border-radius: 16px;
            padding: 24px 32px;
            margin-bottom: 24px;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
        }}

        .info-section h2 {{
            font-size: 18px;
            color: #374151;
            margin-bottom: 12px;
        }}

        .info-item {{
            display: flex;
            align-items: center;
            gap: 8px;
            padding: 8px 0;
            color: #4b5563;
            font-family: 'Courier New', monospace;
            font-size: 14px;
            word-break: break-all;
        }}

        .info-item span.label {{
            color: #9ca3af;
            min-width: 120px;
            font-family: inherit;
        }}

        .matches-container {{
            background: white;
            border-radius: 16px;
            padding: 32px;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
        }}

        .matches-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 24px;
            padding-bottom: 16px;
            border-bottom: 1px solid #e5e7eb;
        }}

        .matches-header h2 {{
            font-size: 22px;
            color: #1f2937;
        }}

        .match-count {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 6px 16px;
            border-radius: 20px;
            font-weight: 600;
        }}

        .match-grid {{
            display: grid;
            gap: 24px;
        }}

        .match-card {{
            border: 2px solid #e5e7eb;
            border-radius: 16px;
            overflow: hidden;
            transition: all 0.3s ease;
        }}

        .match-card:hover {{
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.15);
            transform: translateY(-2px);
        }}

        .match-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 16px 24px;
            background: #f9fafb;
            border-bottom: 1px solid #e5e7eb;
        }}

        .match-number {{
            font-size: 16px;
            font-weight: 600;
            color: #374151;
        }}

        .similarity-badge {{
            display: flex;
            align-items: center;
            gap: 8px;
            padding: 8px 16px;
            border-radius: 20px;
            font-weight: 700;
            font-size: 18px;
            color: white;
        }}

        .match-body {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 2px;
            background: #e5e7eb;
        }}

        .image-panel {{
            background: white;
            padding: 20px;
            display: flex;
            flex-direction: column;
        }}

        .image-wrapper {{
            width: 100%;
            aspect-ratio: 1;
            background: #f3f4f6;
            border-radius: 12px;
            overflow: hidden;
            display: flex;
            align-items: center;
            justify-content: center;
            margin-bottom: 16px;
        }}

        .image-wrapper img {{
            max-width: 100%;
            max-height: 100%;
            object-fit: contain;
        }}

        .image-info {{
            font-size: 13px;
            color: #6b7280;
        }}

        .image-info .path {{
            font-family: 'Courier New', monospace;
            color: #374151;
            margin-bottom: 8px;
            word-break: break-all;
            line-height: 1.5;
        }}

        .image-info .meta {{
            display: flex;
            gap: 16px;
            flex-wrap: wrap;
        }}

        .image-info .meta span {{
            display: flex;
            align-items: center;
            gap: 4px;
        }}

        .no-matches {{
            text-align: center;
            padding: 60px 20px;
            color: #9ca3af;
        }}

        .no-matches svg {{
            margin-bottom: 16px;
            opacity: 0.5;
        }}

        .no-matches h3 {{
            font-size: 20px;
            color: #6b7280;
            margin-bottom: 8px;
        }}

        .footer {{
            text-align: center;
            color: rgba(255, 255, 255, 0.8);
            margin-top: 24px;
            font-size: 14px;
        }}

        @media (max-width: 768px) {{
            .match-body {{
                grid-template-columns: 1fr;
            }}
            
            .header h1 {{
                font-size: 22px;
            }}
            
            .stats-grid {{
                grid-template-columns: 1fr 1fr;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>
                <svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect>
                    <circle cx="8.5" cy="8.5" r="1.5"></circle>
                    <polyline points="21 15 16 10 5 21"></polyline>
                </svg>
                Image Similarity Report
            </h1>
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-label">Folder 1 Images</div>
                    <div class="stat-value">{result.processed_images1}/{result.total_images1}</div>
                </div>
                <div class="stat-card secondary">
                    <div class="stat-label">Folder 2 Images</div>
                    <div class="stat-value">{result.processed_images2}/{result.total_images2}</div>
                </div>
                <div class="stat-card success">
                    <div class="stat-label">Matching Pairs</div>
                    <div class="stat-value">{len(result.matches)}</div>
                </div>
                <div class="stat-card warning">
                    <div class="stat-label">Threshold</div>
                    <div class="stat-value">{result.threshold}%</div>
                </div>
            </div>
        </div>

        <div class="info-section">
            <h2>Comparison Details</h2>
            <div class="info-item">
                <span class="label">Algorithm:</span>
                <strong>{result.algorithm.upper()}</strong>
            </div>
            <div class="info-item">
                <span class="label">Folder 1:</span>
                {html.escape(result.folder1)}
            </div>
            <div class="info-item">
                <span class="label">Folder 2:</span>
                {html.escape(result.folder2)}
            </div>
            <div class="info-item">
                <span class="label">Generated:</span>
                {timestamp}
            </div>
        </div>

        <div class="matches-container">
            <div class="matches-header">
                <h2>Similar Image Pairs</h2>
                <span class="match-count">{len(result.matches)} matches</span>
            </div>
            <div class="match-grid">
                {matches_html}
            </div>
        </div>

        <div class="footer">
            Generated by Image Similarity Tool • {timestamp}
        </div>
    </div>
</body>
</html>
"""

    def _generate_match_card(self, match: MatchResult, index: int) -> str:
        img1_b64 = self._image_to_base64(match.file1)
        img2_b64 = self._image_to_base64(match.file2)
        color = self._get_similarity_color(match.similarity)
        
        return f"""
        <div class="match-card">
            <div class="match-header">
                <span class="match-number">Pair #{index}</span>
                <div class="similarity-badge" style="background: {color}">
                    <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
                        <polyline points="22 4 12 14.01 9 11.01"></polyline>
                    </svg>
                    {match.similarity:.2f}%
                </div>
            </div>
            <div class="match-body">
                <div class="image-panel">
                    <div class="image-wrapper">
                        {'<img src="' + img1_b64 + '" alt="Image 1">' if img1_b64 else '<span style="color: #9ca3af;">Image not available</span>'}
                    </div>
                    <div class="image-info">
                        <div class="path">{html.escape(match.file1)}</div>
                        <div class="meta">
                            <span>
                                <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                    <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                                    <polyline points="17 8 12 3 7 8"></polyline>
                                    <line x1="12" y1="3" x2="12" y2="15"></line>
                                </svg>
                                {self._format_file_size(match.file1_size)}
                            </span>
                            <span>
                                <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                    <circle cx="12" cy="12" r="10"></circle>
                                    <line x1="12" y1="8" x2="12" y2="12"></line>
                                    <line x1="12" y1="16" x2="12.01" y2="16"></line>
                                </svg>
                                Distance: {match.distance}
                            </span>
                        </div>
                    </div>
                </div>
                <div class="image-panel">
                    <div class="image-wrapper">
                        {'<img src="' + img2_b64 + '" alt="Image 2">' if img2_b64 else '<span style="color: #9ca3af;">Image not available</span>'}
                    </div>
                    <div class="image-info">
                        <div class="path">{html.escape(match.file2)}</div>
                        <div class="meta">
                            <span>
                                <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                    <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                                    <polyline points="17 8 12 3 7 8"></polyline>
                                    <line x1="12" y1="3" x2="12" y2="15"></line>
                                </svg>
                                {self._format_file_size(match.file2_size)}
                            </span>
                            <span>
                                <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                    <circle cx="12" cy="12" r="10"></circle>
                                    <line x1="12" y1="8" x2="12" y2="12"></line>
                                    <line x1="12" y1="16" x2="12.01" y2="16"></line>
                                </svg>
                                Distance: {match.distance}
                            </span>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        """
