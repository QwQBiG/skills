# 信纸上的手写笔记

左页把中英文术语和公式写在一起，右页用矩形面积之和估算曲线下的面积。点击图片可以放大查看。

| 深度学习 · 冷色信纸 | 数学笔记 · 暖色信纸 |
| --- | --- |
| [![深度学习笔记中的训练批次与损失函数](deep-learning.png)](deep-learning.png) | [![定积分、矩形求和与训练批次](math-notes.png)](math-notes.png) |
| 第 4 行用单竖 R 表示实数集，右上角是维数 d。第 6 行的求和号一笔连折，上下限贴着符号写。 | 第 1 行的【例一】和区间 [0, 1] 用了两种括号。第 4 行的 ≈ 写两笔，第 8 行的 ~ 只写一笔。 |

实拍样稿里没出现的符号，可以参考[三行公式的写法](../../skills/handwrite-page/references/handwriting.md#实拍里缺少的符号)。公式和前后文字一起写，重复的符号也会随笔势变化。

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
