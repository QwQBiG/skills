# 信纸上的手写笔记

两段笔记各占一页，每页 12 行。第一页可以放大看求和式的上下标。第二页把“响应延迟（Latency）”和“服务质量（QoS）”各自写在同一行。

| 深度学习 · 冷色信纸 | 系统性能评估 · 暖色信纸 |
| --- | --- |
| [![深度学习手写成图](page-01.jpg)](page-01.jpg) | [![性能评估手写成图](page-02.jpg)](page-02.jpg) |

第一页按这份笔记的习惯，用单竖手写 R 表示实数集。下面是同一张成图的原始像素局部，可以对照上标 d 和旁边红线的边缘。

![实数集的手写 R、指数和红色横线](formula-detail.png)

## 纸张与笔迹

两张纸分别实拍，横线的弧度和光影各有差异。排版时按普通汉字估算大小，让分式和上下标自然伸出正文。多页可依次使用下方两张底片和[原版红线信纸](../../skills/handwrite-page/assets/paper/red-ruled/photo.jpg)。

| 第一页底片 | 第二页底片 |
| --- | --- |
| [![冷色信纸](../../skills/handwrite-page/assets/paper/red-ruled-cool/photo.jpg)](../../skills/handwrite-page/assets/paper/red-ruled-cool/photo.jpg) | [![暖色信纸](../../skills/handwrite-page/assets/paper/red-ruled-warm/photo.jpg)](../../skills/handwrite-page/assets/paper/red-ruled-warm/photo.jpg) |

感谢同学贡献笔迹样稿。下图保留了中英文相接时的字距和落笔位置。另有中文叙述、缩写对照和箭头流程可供参考。[查看全部笔迹近景](../../skills/handwrite-page/references/handwriting.md)

![连续三行的中英文混排笔迹](../../skills/handwrite-page/assets/handwriting/focus/mixed-definitions.jpg)

## 试用

```bash
npx skills add QwQBiG/skills --skill handwrite-page
```

合成脚本需要 Python 和 Pillow。在支持图像生成的会话中粘贴两段正文，附上下面的要求。

> 用 $handwrite-page 把下面两段笔记各写一页，轮换信纸，保留大小写和公式。
