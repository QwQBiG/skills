# 信纸上的手写笔记

两段笔记按实际字高连续排在红线信纸上。第一段写到第一页第 12 行，第二段从下一行缩进起笔，接到第二页。放大第一页可以看求和式的上下标，第二页可以对照希腊字母和百分号。

| 第一页 · 深度学习与性能评估开头 | 第二页 · 性能评估续文 |
| --- | --- |
| [![深度学习手写成图](page-01.jpg)](page-01.jpg) | [![性能评估手写成图](page-02.jpg)](page-02.jpg) |

第一页按这份笔记的习惯，用单竖手写 R 表示实数集。下面是同一张成图的原始像素局部，可以对照上标 d 和旁边红线的边缘。

![实数集的手写 R、指数和红色横线](formula-detail.png)

## 纸张与笔迹

感谢同学贡献笔迹样稿。生成这两页时选用了右侧的中英混排样稿，参照中文与 CPU、ALU 等缩写之间的间距。合成时沿左侧信纸的红色实线放置墨迹，纸页的弯曲和光影都来自这张照片。

| 空白信纸 | 中英混排样稿 |
| --- | --- |
| [![红线信纸模板](../../skills/handwrite-page/assets/paper/red-ruled/photo.jpg)](../../skills/handwrite-page/assets/paper/red-ruled/photo.jpg) | [![中英混排笔迹样稿](../../skills/handwrite-page/assets/handwriting/mixed-definitions.jpg)](../../skills/handwrite-page/assets/handwriting/mixed-definitions.jpg) |

其他三份样稿分别展示编号叙述、缩写对照和箭头流程。[查看全部笔迹参考](../../skills/handwrite-page/references/handwriting.md)

## 试用

```bash
npx skills add QwQBiG/skills --skill handwrite-page
```

在支持图像生成的 Codex 会话中粘贴正文，并附上这句要求。合成脚本需要 Python 和 Pillow。

> 用 $handwrite-page 把下面的正文写到默认信纸上，保留分段、大小写和公式。
