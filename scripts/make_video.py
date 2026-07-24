#!/usr/bin/env python3
"""📌 个股深度研究视频 — 视频合成模板
每次用：改 SLIDES 变量
"""
import os, subprocess, re

SLIDES      = 8  # ← 改成实际页数
IMG_DIR     = "/tmp/ppt_slides"
AUDIO_DIR   = "/tmp/ppt_audio"
OUTPUT_FINAL = "/tmp/video_final.mp4"

FFMPEG = os.path.expanduser("~/.local/lib/python3.12/site-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v7.0.2")
if not os.path.exists(FFMPEG):
    FFMPEG = "ffmpeg"

def get_duration(fpath):
    r = subprocess.run([FFMPEG, '-i', fpath], capture_output=True, text=True)
    m = re.search(r'Duration: (\d+):(\d+):(\d+\.\d+)', r.stderr)
    if m: return float(m.group(1))*3600 + float(m.group(2))*60 + float(m.group(3))
    return 5.0

durations = []
for i in range(1, SLIDES+1):
    d = get_duration(f"{AUDIO_DIR}/slide_{i}.wav")
    durations.append(d)
    print(f"  Slide {i}: {d:.1f}s")

print(f"\n总时长: {sum(durations):.1f}s")

lines = []
for i in range(1, SLIDES+1):
    img = f"{IMG_DIR}/slide_{i}.png"
    wav = f"{AUDIO_DIR}/slide_{i}.wav"
    out = f"/tmp/clip_{i:02d}.mp4"
    dur = durations[i-1]
    frames = int(dur * 25)
    print(f"  Rendering slide {i} ({dur:.1f}s)...")
    subprocess.run([
        FFMPEG, "-y", "-loop", "1", "-i", img, "-i", wav,
        "-vf", f"zoompan=z='1+0.004*min(1,on/{frames})':d={frames}:s=1920x1080:fps=25",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-pix_fmt", "yuv420p",           # 🚨 必要！
        "-c:a", "aac", "-b:a", "128k", "-shortest", out
    ], check=True, capture_output=True)
    lines.append(f"file '{out}'")

concat = "/tmp/concat_list.txt"
with open(concat, "w") as f:
    f.write("\n".join(lines))

print("Concat...")
subprocess.run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", concat, "-c", "copy", "/tmp/raw.mp4"], check=True)

print("Final compression...")
subprocess.run([
    FFMPEG, "-y", "-i", "/tmp/raw.mp4",
    "-vf", "scale=1280:720",
    "-c:v", "libx264", "-preset", "medium", "-crf", "23",
    "-pix_fmt", "yuv420p",               # 🚨 必要！
    "-c:a", "aac", "-b:a", "96k",
    "-movflags", "+faststart", OUTPUT_FINAL
], check=True)

size = os.path.getsize(OUTPUT_FINAL) / 1024
print(f"\n✅ 完成: {OUTPUT_FINAL} ({size:.0f} KB / {size/1024:.1f} MB)")

# Cleanup
for i in range(1, SLIDES+1):
    try: os.remove(f"/tmp/clip_{i:02d}.mp4")
    except: pass
try: os.remove(concat)
except: pass
try: os.remove("/tmp/raw.mp4")
except: pass
