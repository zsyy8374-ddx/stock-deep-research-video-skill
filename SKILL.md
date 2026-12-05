---
name: 个股深度研究视频
description: 个股深度研究PPT+视频流水线。用python-pptx生成蓝白商务风PPT（字号≥15，页数按内容灵活），导出图片→Edge TTS配音→ffmpeg合成视频→加背景音乐→两件套发邮箱。触发词："个股深度研究视频:文件名.docx"或"做个股视频"。
---

# 个股深度研究视频 — PPT+视频完整流水线

个股深度研究报告专用的PPT制作+视频合成流水线。独立于通用PPT视频流程。操作对象是DOCX研究报告，输出PPTX和MP4两件套发邮箱。

## 完整流程（共6步）

```mermaid
flowchart LR
  A[Step1: 读取DOCX] --> B[Step2: python-pptx生成PPT]
  B --> C[Step3: PS导出PNG]
  C --> D[Step4: EdgeTTS配音]
  D --> E[Step5: ffmpeg合成视频+配乐]
  E --> F[Step6: 邮箱发送两件套]
```

---

## Step 1 — 读取DOCX

从 `C:\Users\Lenovo\Downloads\文件名.docx` 读取，用 python-docx 解析全文内容。

```python
from docx import Document
doc = Document("C:\\Users\\Lenovo\\Downloads\\文件名.docx")
for p in doc.paragraphs:
    if p.text.strip(): print(p.text)
```

## Step 2 — python-pptx 生成PPT

**规则（严格执行）：**
- 🎨 风格：蓝白商务风（`BG_DARK=0x0A2540`, `ACCENT_BLUE=0x1D4ED8`, 白底）
- 📄 页数：**不限制**，根据报告内容灵活确定页数
- 🔤 字号：**所有地方 ≥ 15pt**（包括免责声明）
- 📋 结构参考模板（按内容灵活调整）：
  1. 封面（股票代码+名称+核心标签）
  2. 公司概况（主营业务+转型方向）
  3. 财务分析（关键指标+拐点判断）
  4. 核心催化剂（PEEK/超节点/并购等）
  5. 题材/技术优势深度
  6. 技术面+资金面分析
  7. 机构观点+估值分析
  8. 风险提示
  9. 综合评分+结束页

**配色常量：**
```python
BG_DARK    = RGBColor(0x0A,0x25,0x40)  # 深蓝底
BG_MID     = RGBColor(0xF5,0xF7,0xFA)  # 浅灰卡片
WHITE      = RGBColor(0xFF,0xFF,0xFF)
TEXT_DARK  = RGBColor(0x0A,0x25,0x40)
TEXT_BODY  = RGBColor(0x42,0x54,0x66)
BLUE       = RGBColor(0x1D,0x4E,0xD8)
GREEN      = RGBColor(0x0E,0x9F,0x6E)
ORANGE     = RGBColor(0xD9,0x77,0x06)
RED        = RGBColor(0xDC,0x26,0x26)
LIGHT_GRAY = RGBColor(0x88,0x98,0xAA)
```

**字号常量：**
```python
SZ_MIN  = 15   # 最小（免责声明）
SZ_BODY = 16   # 正文
SZ_H3   = 18   # 小标题
SZ_H2   = 26   # 页面标题
SZ_H1   = 34   # 大标题
SZ_COV  = 64   # 封面股票名
SZ_NUM  = 40   # 评分数字
SZ_TAG  = 15   # 标签
```

**辅助函数（直接用）：**
```python
def bg(slide, color):     # 背景色
def rect(slide,l,t,w,h,c): # 矩形
def rnd(slide,l,t,w,h,c):  # 圆角矩形
def tb(slide,l,t,w,h,txt,sz,clr,bold,align):  # 文本框
def lines(slide,l,t,w,h,items,sz,clr):  # 多行文字（支持 |COLOR）
def tag(slide,x,y,txt,bg,fg):  # 标签
```

**参考脚本：** `/tmp/create_hengwei_pptx.py`、`/tmp/create_fuchun_pptx.py`

## Step 3 — PPT导出为图片

用 Windows PowerShell COM 调用 PowerPoint 导出每页为 PNG（1920×1080）：

```powershell
$pptPath = "C:\tmp\xxx.pptx"
$outDir  = "C:\tmp\ppt_slides"
New-Item -ItemType Directory -Force -Path $outDir | Out-Null
$ppt = New-Object -ComObject PowerPoint.Application
$pres = $ppt.Presentations.Open($pptPath, 1, 0, 0)
foreach ($slide in $pres.Slides) {
    $idx = $slide.SlideIndex
    $slide.Export("$outDir\slide_$idx.png", "PNG", 1920, 1080)
}
$pres.Close(); $ppt.Quit()
```

**注意：** `ppt.Visible = 0` 在服务模式下不允许，跳过即可（不影响导出）。

**运行方式：**
```bash
cp /tmp/xxx.pptx /mnt/c/tmp/
WIN_PS1=$(wslpath -w ~/.openclaw/skills/个股深度研究视频/scripts/export_ppt.ps1)
/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$WIN_PS1"
cp -r /mnt/c/tmp/ppt_slides/ /tmp/ppt_slides/
```

## Step 4 — 生成中文配音

用 Edge TTS 神经网络语音（`zh-CN-YunjianNeural` 男声，播报风格）。

**模板脚本位置：** `scripts/gen_tts.py`

**每页解说词要求：**
- 每页150-300字
- 口语化（"因此"→"所以"，"该方案"→"这个方案"）
- 前一句过渡、中间核心数据、后一句总结

**运行：**
```bash
python3 ~/.openclaw/skills/个股深度研究视频/scripts/gen_tts.py
```

## Step 5 — 合成视频

**模板脚本位置：** `scripts/make_video.py`

**流程：**
1. 每页独立渲染：图片 + Ken Burns缩放 + 配音
2. 每页时长=配音时长（不加padding）
3. 干净拼接（不用fade/fadeout）
4. 加背景音乐（Windswept，音量0.5）
5. 压缩到720p，CRF 23
6. **必加 `-pix_fmt yuv420p`**（两处）

**运行：**
```bash
python3 ~/.openclaw/skills/个股深度研究视频/scripts/make_video.py
```

## Step 6 — 发邮箱

收件人：`1628354330@qq.com`  
主题：「🛰️ 个股深度研究 · 股票名 · 视频+PPT」  
附件：PPT源文件(.pptx) + 视频(.mp4) 两件套

在运行发信示例的本机安全设置 `QQMAIL_PASS` 环境变量。不要把授权码写入文件、命令示例或提交到 GitHub。

```javascript
const qqMailPass = process.env.QQMAIL_PASS;
if (!qqMailPass) {
  throw new Error('未设置 QQMAIL_PASS，已停止发信。');
}
const nodemailer = require('/home/ddx/.openclaw/workspace/node_modules/nodemailer');
const t = nodemailer.createTransport({
  host:'smtp.qq.com', port:465, secure:true,
  auth:{user:'1628354330@qq.com', pass:qqMailPass}
});
t.sendMail({
  from:'1628354330@qq.com', to:'1628354330@qq.com',
  subject:'🛰️ 个股深度研究 · 股票名 · 视频+PPT',
  attachments: [{filename:'xxx.pptx', path:'/tmp/xxx.pptx'}, {filename:'xxx.mp4', path:'/tmp/xxx.mp4'}]
});
```

---

## 🚨 铁律清单（每次执行前检查）

| # | 检查项 | 方法 |
|---|--------|------|
| 1 | ✅ 字号≥15 | `grep -oP 'Pt\(\d+' script.py \| grep -v 'Pt(1[5-9]\|Pt([2-9]'` 检查 |
| 2 | ✅ yuv420p | `grep "pix_fmt" make_video.py` → 至少2行 |
| 3 | ✅ 视频≤25MB | `ls -lh /tmp/xxx.mp4` |
| 4 | ✅ PPT、视频两件套 | 检查两个附件都加了 |
| 5 | ✅ 禁用词过滤 | 不含"Serenity""股神" |
| 6 | ✅ 页数合理 | 按内容灵活，不硬性限制 |
| 7 | ✅ 配色蓝白 | bg 用 BG_DARK, card 用 BG_MID |
| 8 | ✅ 邮箱已发送 | 确认 sendMail 返回 success |

## 参考脚本

| 文件 | 说明 |
|------|------|
| `scripts/create_ppt.py` | python-pptx PPT生成模板 |
| `scripts/export_ppt.ps1` | PowerShell PPT→PNG |
| `scripts/gen_tts.py` | EdgeTTS配音生成模板 |
| `scripts/make_video.py` | ffmpeg视频合成模板 |
| `scripts/send_mail.py` | 邮箱发送模板 |
| `/tmp/create_hengwei_pptx.py` | 恒为科技完整示例 |
| `/tmp/create_fuchun_pptx.py` | 富春染织完整示例 |
