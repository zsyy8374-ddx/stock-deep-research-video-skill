#!/usr/bin/env python3
"""📌 个股深度研究视频 — 配音生成模板
每次用：改 narrations 列表（每页150-300字口语解说词）
"""
import asyncio, os

narrations = [
    # Slide 1 - 封面
    "大家好，今天带来（股票名）的深度研究报告。（一句话概括核心逻辑）",

    # Slide 2 - 公司概况
    "（公司概况介绍，主营结构、转型方向、概念板块）",

    # Slide 3 - 财务分析
    "（财务核心数据、拐点判断、关键指标解读）",

    # Slide 4 - 核心催化剂
    "（核心催化剂详解——PEEK/超节点/并购等）",

    # Slide 5 - 技术面+资金面
    "（技术形态、资金流向、主力动向分析）",

    # Slide 6 - 风险提示
    "（风险因素提示）",

    # Slide 7 - 综合评分
    "（四视角评分总结，综合判断）",

    # Slide 8 - Ending
    "以上就是对（股票名）的完整深度研究，感谢观看。邓先AI研究出品。",
]

async def main():
    for i, text in enumerate(narrations):
        idx = i + 1
        out = f"/tmp/ppt_audio/slide_{idx}.wav"
        os.makedirs("/tmp/ppt_audio", exist_ok=True)
        cmd = f'edge-tts --voice zh-CN-YunjianNeural --text "{text}" --write-media "{out}"'
        print(f"[{idx}/{len(narrations)}] Generating...")
        proc = await asyncio.create_subprocess_shell(cmd, shell=True)
        await proc.wait()
        print(f"  -> {out}")

if __name__ == "__main__":
    asyncio.run(main())
