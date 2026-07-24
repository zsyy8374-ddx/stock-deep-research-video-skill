#!/usr/bin/env python3
"""📌 个股深度研究视频 — 视频合成模板（含背景音乐）
每次用：改 SLIDES 变量
"""
import os, subprocess, re, urllib.request

SLIDES      = 8  # ← 改成实际页数
IMG_DIR     = "/tmp/ppt_slides"
AUDIO_DIR   = "/tmp/ppt_audio"
OUTPUT_BARE = "/tmp/video_bare.mp4"     # 无配乐版
OUTPUT_FINAL = "/tmp/video_final.mp4"   # 最终版（含配乐）

FFMPEG = os.path.expanduser("~/.local/lib/python3.12/site-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v7.0.2")
if not os.path.exists(FFMPEG):
    FFMPEG = "ffmpeg"

BG_MUSIC_URL = "https://drive.usercontent.google.com/download?id=1XmyO52dMDMlbh1szZ5mHax7v0r9B7GJ3&export=download&confirm=t"
BG_MUSIC_LOCAL = "/tmp/bg_music.mp3"
LOOPED_BG = "/tmp/looped_bg.mp3"

def get_duration(fpath):
    r = subprocess.run([FFMPEG, '-i', fpath], capture_output=True, text=True)
    m = re.search(r'Duration: (\d+):(\d+):(\d+\.\d+)', r.stderr)
    if m: return float(m.group(1))*3600 + float(m.group(2))*60 + float(m.group(3))
    return 5.0

# ── Step 1: 获取配音时长 ──
durations = []
for i in range(1, SLIDES+1):
    d = get_duration(f"{AUDIO_DIR}/slide_{i}.wav")
    durations.append(d)
    print(f"  Slide {i}: {d:.1f}s")

total_secs = sum(durations)
print(f"\n总时长: {total_secs:.1f}s")

# ── Step 2: 渲染每页（图片+配音+Ken Burns）──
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

# ── Step 3: 拼接 → 无配乐版 ──
concat = "/tmp/concat_list.txt"
with open(concat, "w") as f:
    f.write("\n".join(lines))

print("Concat...")
subprocess.run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", concat, "-c", "copy", "/tmp/raw.mp4"], check=True)

print("Compress 720p...")
subprocess.run([
    FFMPEG, "-y", "-i", "/tmp/raw.mp4",
    "-vf", "scale=1280:720",
    "-c:v", "libx264", "-preset", "medium", "-crf", "23",
    "-pix_fmt", "yuv420p",               # 🚨 必要！
    "-c:a", "aac", "-b:a", "96k",
    "-movflags", "+faststart", OUTPUT_BARE
], check=True)

# ── Step 4: 加背景音乐（Windswept）──
print("Bg music...")
if not os.path.exists(BG_MUSIC_LOCAL):
    print("  Downloading Windswept...")
    try:
        urllib.request.urlretrieve(BG_MUSIC_URL, BG_MUSIC_LOCAL)
        print(f"  Downloaded {os.path.getsize(BG_MUSIC_LOCAL)/1024:.0f}KB")
    except Exception as e:
        print(f"  Download failed: {e}, skipping bg music")
        # Copy bare to final
        subprocess.run(["cp", OUTPUT_BARE, OUTPUT_FINAL])
    else:
        # Loop bg music enough for the video duration
        loops = max(2, int(total_secs / 92) + 2)  # Windswept ~92s
        print(f"  Looping bg music ({loops}x)...")
        subprocess.run([
            FFMPEG, "-stream_loop", str(loops), "-i", BG_MUSIC_LOCAL,
            "-af", "volume=2.0", "-y", LOOPED_BG
        ], check=True, capture_output=True)

        # Mix
        print("  Mixing audio...")
        subprocess.run([
            FFMPEG, "-i", OUTPUT_BARE, "-i", LOOPED_BG,
            "-filter_complex",
            "[1:a]volume=0.5[bg];[0:a]volume=1.0[nar];[nar][bg]amix=inputs=2:duration=first[audio]",
            "-map", "0:v", "-map", "[audio]",
            "-c:v", "copy", "-c:a", "aac",
            "-movflags", "+faststart", "-y", OUTPUT_FINAL
        ], check=True)
else:
    # Already downloaded, use cached
    loops = max(2, int(total_secs / 92) + 2)
    print(f"  Looping bg music ({loops}x)...")
    subprocess.run([
        FFMPEG, "-stream_loop", str(loops), "-i", BG_MUSIC_LOCAL,
        "-af", "volume=2.0", "-y", LOOPED_BG
    ], check=True, capture_output=True)
    print("  Mixing audio...")
    subprocess.run([
        FFMPEG, "-i", OUTPUT_BARE, "-i", LOOPED_BG,
        "-filter_complex",
        "[1:a]volume=0.5[bg];[0:a]volume=1.0[nar];[nar][bg]amix=inputs=2:duration=first[audio]",
        "-map", "0:v", "-map", "[audio]",
        "-c:v", "copy", "-c:a", "aac",
        "-movflags", "+faststart", "-y", OUTPUT_FINAL
    ], check=True)

size = os.path.getsize(OUTPUT_FINAL) / 1024
print(f"\n✅ 完成: {OUTPUT_FINAL} ({size:.0f} KB / {size/1024:.1f} MB)")

# ── Cleanup ──
for i in range(1, SLIDES+1):
    try: os.remove(f"/tmp/clip_{i:02d}.mp4")
    except: pass
try: os.remove(concat); os.remove("/tmp/raw.mp4"); os.remove(OUTPUT_BARE)
except: pass
