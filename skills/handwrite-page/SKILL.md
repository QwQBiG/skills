---
name: handwrite-page
description: 参照整行手写样稿，把中文、计算机术语、代码或公式写到实拍信纸上。适用于生成手写图片、更换纸张或补充笔迹参考。
---

# 把正文写到信纸上

脚本与默认素材在本 Skill 目录，任务存入当前工作目录的 `output/<任务>/`。

## 先看已有墨稿

只调浓淡或清晰度，复用墨稿和页配置，直接合成新文件。换纸、改字号或缩进时按新宽度重新排版，保留完整词组。改正文只重写受影响的行组，复核后续分页。

## 新写正文

1. 保存一份原文，保留分段、指定换行与分页、大小写、缩进和符号。仅按要求补写答案。红线纸每页 14 行，字高约为行距四成。按可写宽度尽量写满，将中文术语和括号译名、公式、数值与单位成组换行。句末标点随前文，段末若只剩一两字，连前一词一起移下。
2. 按[笔迹索引](references/handwriting.md)选一至两张近景复用。遇到实拍中缺少的数学符号或括号，按索引选用辅助图和一句笔法提示。用内置生图把本批逐行原文写成透明墨迹，公式与邻字同笔连写，行间留出贯穿整幅的空白。样稿文字仅供观察。
3. 对照底稿逐行核对文字、箭头、运算符、上下限、角标和各层括号。有错漏或符号像印刷体时，带上左右邻字只重写受影响的行组。实数集需要区分双线体时手写第二竖，用户惯写普通 R 时参照 MAR 的单竖与斜腿。

## 合成

Python 需有 Pillow。将示例中的 Skill 目录换为本文件实际位置。单页默认用原底图，多页将 `$paper` 末尾的 `red-ruled/template.json` 换为 `rotation.json`，按页码轮换冷色、暖色、原底图。每页单独运行，替换文件名、页码和行数。`--paragraph` 只填段首行号，续页接上段时省略。已有配置只跑合成命令。

```powershell
$skill = ".agents/skills/handwrite-page"
$job = "output/demo"
$paper = "$skill/assets/paper/red-ruled/template.json"
python "$skill/scripts/prepare_page.py" "$job/page-01.json" --sheet "$job/ink-01.png" 7 --template "$paper" --page-number 1 --paragraph 1
python "$skill/scripts/compose.py" "$paper" "$job/page-01.json" "$job/page-01.png"
```

检查退出码。行宽超限时调整断句，粘连、孤立符号或更换素材见[排版细节](references/layout.md)。检查整页行尾与落线，按原始像素核对公式和墨迹边缘，交付时标明存疑字符。
