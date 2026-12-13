# 从原稿判断怎样排

保留用户指定的字句、题号与强调。先看读者接下来要做什么，再选版式。下列页码指[综合样例](../assets/specimen.pdf)，对应写法见[源码](../assets/specimen.tex)。

## 例题内的短标签

第 3 页的例题先给定均匀磁场，要求验证一个矢势。题干只有一句，解答则有引导、偏导运算和结果讨论。例题总标题和步骤分开，题干与内容接排。第 5 页的自测提示、答案同理。

```latex
\begin{LectureExample}[均匀磁场的一个矢势]
\LectureLabel{题干}设均匀磁场为 $\boldsymbol B=B_0\boldsymbol e_z$，
验证 $\boldsymbol A=-B_0y\boldsymbol e_x$。
\LecturePart{解答}
将 $A_x=-B_0y$、$A_y=A_z=0$ 代入旋度的分量式，得
\[
 B_x=B_y=0,\qquad B_z=-\frac{\partial A_x}{\partial y}=B_0 .
\]
\end{LectureExample}
```

## 比较关系与演绎推导

“从式（4.5.16）可以看出”后分别给出三个场分量的空间因子。三项回答同一个比较问题，可以并排，后接共用的正弦和余弦曲线。保留比例号与下标，别把空间因子当作完整场量。若窄栏放不下就改成纵向对齐。

```latex
\[
 E_y\propto\sin\frac{\pi x}{a},\qquad
 H_x\propto\sin\frac{\pi x}{a},\qquad
 H_z\propto\cos\frac{\pi x}{a}.
\]
```

第 4 页由投影积分得到磁场的两步则按等号纵向对齐。逐式有框和原号的关系可如下排，原文中的解释仍留在对应的两组之间。

```latex
\begin{align}
  \Aboxed{\boldsymbol e_n\times\boldsymbol E&=0}\tag{4.4.5}\\*
  \Aboxed{\boldsymbol e_n\times\boldsymbol H&=\boldsymbol\alpha}\tag{4.4.6}
\end{align}
```

## 图注、表题与段尾

第 4 页的右分图说明原来只剩“单位。”另起一行，总图注只剩“值。”。分别让“横轴以线圈半径为单位。”和“可对照距离定义和函数取值。”整体换行。第 5 页短表题以表格中心为轴。确认高分式与横线留白，不要全表等比例缩小。

正文若在“电磁”后换行而只剩“波。”，可写成 `允许存在的\allowbreak\mbox{电磁波。}`。只保护必要词组，避免把前一行字距撑开。重新编译后检查所在行、相邻公式和下页。

## 公式汇总后跟六道自测

实页上表格已经同页，六问却分成五加一时，先检查表格前后与相邻公式是否重复留白。可在组内局部调节 `\LTpre`、`\LTpost` 和 `LectureDisplayPadding`，保留表格行高。标题前按组高预留行数，列表内再选择合适的题间距。

```latex
\LectureKeepLines{7}
\subsubsection*{本节自测}
\begin{itemize}[itemsep=1pt]
  \item[\(\square\)] 为什么引入时谐形式后，波动方程可以转化为亥姆霍兹方程？
  % 按原稿列出其余问题
\end{itemize}
```

七行是单行短题组的试排值。出现多行题干时按实际高度重新估计。若整组后移会造成大块空白，优先在两个自然题组之间分页。
