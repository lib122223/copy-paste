"""
一键转写音频/视频文件
用法: python transcribe.py <音频文件路径> [--model medium]
首次使用会自动下载模型（tiny/base/small/medium/large-v3，越大越准越慢）
"""

import sys
import os
import whisper
import argparse
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="一键转写音频为文字")
    parser.add_argument("file", help="音频或视频文件路径")
    parser.add_argument("--model", default="medium", help="模型大小: tiny/base/small/medium/large-v3 (默认: medium)")
    parser.add_argument("--language", default="zh", help="语言 (默认: zh/中文)")
    parser.add_argument("--output", help="输出文件路径 (默认: 同目录同名的 .md 文件)")
    args = parser.parse_args()

    filepath = Path(args.file)
    if not filepath.exists():
        print(f"文件不存在: {args.file}")
        sys.exit(1)

    print(f"正在加载 Whisper {args.model} 模型...（首次使用会下载，约 1.5GB，请耐心等待）")
    model = whisper.load_model(args.model)
    print("模型加载完毕")

    print(f"正在转写: {filepath.name}")
    result = model.transcribe(
        str(filepath),
        language=args.language,
        verbose=True,
    )

    # 生成 markdown 笔记
    output = args.output or str(filepath.with_suffix(".md"))
    sections = _split_into_sections(result["segments"])

    with open(output, "w", encoding="utf-8") as f:
        f.write(f"# 转写笔记: {filepath.stem}\n\n")
        f.write(f"**原始文件**: {filepath.name}\n")
        f.write(f"**模型**: {args.model} | **语言**: {args.language}\n\n")
        f.write("---\n\n")

        if sections:
            for title, text in sections:
                if title:
                    f.write(f"## {title}\n\n")
                f.write(f"{text}\n\n")
        else:
            f.write(result["text"])

        f.write(f"\n---\n*由 Whisper {args.model} 模型自动生成*")

    print(f"\n转写完成，保存至: {output}")


def _split_into_sections(segments):
    """简单分段：相邻段落之间如果有较长停顿则分段"""
    if not segments:
        return []
    sections = []
    current_title = ""
    current_text = []
    for i, seg in enumerate(segments):
        if i > 0:
            gap = seg["start"] - segments[i - 1]["end"]
            if gap > 3.0:
                sections.append((current_title, " ".join(current_text)))
                current_title = f"段落 {len(sections) + 1}"
                current_text = []
        if not current_text:
            current_title = f"段落 {len(sections) + 1}"
        current_text.append(seg["text"].strip())
    if current_text:
        sections.append((current_title, " ".join(current_text)))
    return sections


if __name__ == "__main__":
    main()
