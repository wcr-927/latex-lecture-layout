# 共享样式用法

将 `assets/main.tex` 与 `assets/lecture.sty` 放在同一目录，用 XeLaTeX 编译。`specimen.tex` 与样式文件并放即可重建综合样例。最小模板用 `ctexart` 排单主题短讲，综合样例用 `ctexbook` 排含章的长讲义；均采用 `fontset=fandol`。

## 采用与调整样式

继承任务指定的视觉基准。短讲可用 `ctexart`，有章的讲义可用 `ctexbook`。总标题用 `\LectureTitle`，带独立目录时用 `\LectureContents`。节选教材按原书设置计数器。一般讲义用章／阶段、1.1、1.1.1 表示从属层级；剥离重复的手写前缀，保留题名中的引用号。短章题让阶段号与名称同排，长题按版心自然折行，兼顾词组完整。正文由标题命令决定，`secnumdepth` 管自动编号，`tocdepth` 管目录；书签默认跟随目录。章型讲义若需纸面列到节、书签收到子节，可设 `\setcounter{tocdepth}{1}` 与 `\hypersetup{bookmarksdepth=2}`，正文子题继续独立排。

## 默认版式

| 元素 | 设置 |
|---|---|
| 页面与颜色 | A4 单栏，四边 21 mm。纸色 `#F4F4F0`，普通文字及公式 `#1E1E1E`，楷体说明 `#6D6D69` |
| 字体 | 中文普通字 FandolSong Regular，粗体 FandolSong Bold，图注与辅助说明 FandolKai。西文与数字用 Latin Modern Roman。公式用经典 Computer Modern 数学字体，配 AMS 符号及 esint 扩展积分 |
| 章、学习阶段、讲义总标题 | 24.88 pt 粗宋体，独立居中。章／阶段由 `\chapter` 实现 |
| 正式节／正式子节 | `\section` 17.28 pt、`\subsection` 14.4 pt，均加粗独立成行；即使不编号或不进目录也保有相应层次 |
| 局部教学标题 | 12 pt 加粗，独立成行。用 `\subsubsection`、`\LecturePart` 或有次序的 `\LectureStep` 引出完整解释、多段正文或推导 |
| 段首关键词 | 12 pt 加粗，与紧随其后的短说明接排。用于术语、角色或提示标签 |
| 正文 | 12 pt，基线 20 pt，段间距约 3.5 pt，两端对齐，首行缩进两个汉字 |
| 独立公式 | 通常上下各 10 pt，短间距 8 pt |
| 多行公式 | 普通行基线约 21 pt，较高的行按实际高度留约 6 pt 行间空间 |
| 图注与辅助说明 | 10.5 pt 楷体，基线 17 pt，图注续行与说明首字对齐 |
| 表格 | 11 pt，普通行以 20 pt 为基准，高公式可上下各留约 3 pt |
| 目录 | 11 pt、基线约 16.5 pt。章、节、子节依次缩进，章组有额外间隔 |
| 页眉与页码 | 12 pt 常规字重。页眉左为讲义名，右为章名（短讲为节名），下设细线。页码居中。目录及章首页使用简洁页式 |

同级标题的字号、对齐与上下留白一致。读完后续段落再判断：统领多段解释的题名独立成行，只给当句命名的标签可与正文接排。正式题名中的数学可用 PDF 字符串或导航短题名；正文保留题意。

## 教学内容

| 内容 | 环境或命令 |
|---|---|
| 定义、定理、性质 | `LectureDefinition`、`LectureTheorem`、`LectureProperty` |
| 证明与推导 | `LectureProof` 与 `LectureDerivation`。在长过程中用 `\LectureStep{编号}{主题}` 展开局部步骤 |
| 例题 | `LectureExample`。总题名独立成行。单句题干用 `\LectureLabel{题干}` 接排，多段题干或推导用 `\LecturePart{题干}`、`\LecturePart{解答}`、`\LecturePart{结果讨论}` 分段 |
| 解释、辨析 | `LectureExplanation[问题或主题]`，其中方括号为环境的可选标题 |
| 关键结论 | `LectureConclusion`。需要呈现原稿关键式的方框时用 `\LectureKeyFormula{...}` |
| 补充说明 | `LectureNote`。辅助文字用灰色楷体。参与论证的文字用普通正文或 `LectureExplanation` |
| 知识总结 | `LectureSummary`。可用结构化段落、列表、概念对照表或公式汇总 |
| 练习与自测 | `LectureExercise` 与 `LectureSelfTest`。短提示、答案用 `\LectureLabel{提示}`、`\LectureLabel{答案}` 接排，含多步推导时改用 `\LecturePart` |

原稿中的命题或引理可沿用工程已有的命名定理环境。无编号的小段可用 `\LecturePart{引理}` 保留名称，再接 `LectureProof`；有编号且需要回引时使用带计数器和标签的命题环境。

这些环境的正文随页面正常流动，可容纳公式、表格和列表。章型讲义的编号环境各自在章内连续编号，用法为 `\begin{LectureExample}[题名]`。在第二个可选参数中填写已有编号，如 `\begin{LectureExample}[题名][A.2]\label{ex:old}`，标题和 `\ref` 会采用指定编号。手工原号仍占一个计数位置。同章同类中，后续自动编号跳过已显示的编号。若手填号与前文重号，编译会报错。先核实原号，补充题可用明确的附加编号或无编号形式，不能擅自改教材编号。不同环境分别计数。使用星号环境如 `LectureDefinition*` 排无编号内容。

## 公式、强调与分页

读完整句判断公式的作用。句子只是命名或指向一个变量、函数或测量对象时，可把它接回句中；作为定义、条件、推导变形或物理结论时，按讲解所需独立显示。短关系也可能值得停下来读。保留原编号、有教学意义的方框与有效粗斜体；原稿特意框出一个可观测量时，符号虽短也保留焦点。

推导按“引导语—等式—说明—下一步”纵向阅读；重复等号可用 `align`，单个长式可在 `equation` 内用 `aligned`。比较同一条件下的几个分量时可并列，靠近共用图示。原稿若逐式有框且需要比较左右两侧，可在 `align` 里用 `\Aboxed{左端&=右端}`，逐个保留原号。一般条件、特例、最终结论之间用解释和组间距区分。保留中间步骤、原号及数学分组。让引导句接着显示公式，去除空段和额外竖距的叠加；实页检查高分式、上下限、公式前后与页界。

按文档用途选择全篇一致的章／阶段起页策略：分次学习的长讲义通常另页起章，短答疑可连续排。标题带首段，公式或释义表带引导。若阶段末页只落几个字，连看末两页，把页界放在完整的总结或练习之前。图前反复留下半页空白时，检查固定预留与不可拆容器是否重复，以实际图高安排位置。

优先保持定义与定义式、题干与解答开头、图与解释、短自测组的连续性。短组总高度已知时，可在标题前放 `\LectureKeepLines{7}` 预留约七行。行数应根据实际高度调整，过长的清单按题组自然分页。若已有足够空间，只需消除重复预留。对跨页的推导只保护关键转折处，如用 `\\*` 将两行相连。

检查末行只剩一两个汉字和标点的地方。先回看前一句，辨别独立引导语与术语被拆开的情形。可在词组前给出断点并保护短词组，如 `\allowbreak\mbox{电磁波。}`。避免套住整句。复查行末字距、标点及溢出，必要时缩短保护范围。数值与单位在同一数学段内用细空连接，如 `$66.1\,\mu\mathrm{m}$`。对照[排版实例](examples.md)。

## 图幅与图文位置

按关系选形式：同一论证用自然段，操作先后用列表，共同维度上的对象可用三线表或并排对照，因果链可用带方向的简图。保留条件、比较维度和连接的含义。简单几何示意或同尺度小图可并排。定量曲线与复杂科研原图在最终 A4 阅读尺寸上辨认最小刻度、单位、图例、误差棒和面板标签。依实页选择整宽、并排或沿面板边界拆分，保留共同尺度与图例。按原图来源区分数据和示意。让完整引导句将读者带到图，图后接对应解释；浮动体只在完整阅读单元之间落位。翻查前后页，尤其是跨栏图和高图，发现图插入半句或推导中间时调整当地浮动范围或采用就地排图。

## 三线表与并排图文

- **整表位置**。短表用 `tabular` 按内容定宽居中。需要给长说明换行时，用 `tabularx` 按阅读所需定宽。并排图表以各自栏宽为准。长表用 `longtable[c]` 居中并重复表头，使续表与首段同宽、同轴。
- **列和行**。简短标签、短公式和格式一致的读数适合居中，同一列的表头和内容共用一条中线。较长的说明文字连同表头左对齐。比较位数不同的读数时可按小数点对齐，表头居中放在整组读数上方。用 `\LectureTableStyle` 设置表格字体和常规行距，用 `\LectureTableFormula{...}` 给高公式上下留出空间。
- **横线两端**。三线表的横线要伸出最外侧表头和单元格文字，左右留白对称。每端 6 pt 是默认值，紧凑的并排表可从 5 pt 试排。默认 `tabular` 的外侧 `\tabcolsep` 已提供留白。自定义列格式时，两端用 `@{\LectureTablePadding}` 显式设置留白，`@{}` 会去除这一段外侧空间。`\setlength{\LectureTableInset}{5pt}` 可在局部调整留白。

```latex
\begin{LectureTable}
  \centering
  \begin{tabular}{@{\LectureTablePadding}ccc@{\LectureTablePadding}}
    \toprule
    变量 & 表达式 & 数值\\
    \midrule
    归一化频率 & $f/f_0$ & 1.25\\
    \bottomrule
  \end{tabular}
\end{LectureTable}
```

- **图注和并排图文**。标准 `\caption` 使用灰色楷体。单行表题居中，长表题与图注采用悬挂缩进。检查分图与总图注的短尾行、单位和图例。并排表先齐顶部和表头，独立的表不必硬凑底线。小型并排图表用 `\begin{LecturePanel}{宽度}`。在各面板用同一高度的 `LecturePanelGraphic` 容纳图形，再用 `\LecturePanelCaption{...}` 对齐说明基线。TikZ 中可采用 `lecture figure` 及 `lecture field` 等样式，PGFPlots 可采用 `lecture axis`。用相对位置保持标签、箭头与曲线可辨。

## 项目参数

用 `\usepackage[print]{lecture}` 切换白底。实现经过试排确认的调整时，可在加载后重设 `LecturePaper`、`LectureText`、`LectureNoteText` 命名颜色及 `\geometry`。全篇 `\LectureBodySize`、`\LectureBodyLeading`、`\LectureParagraphSkip`、`\LectureDisplaySkip`、`\LectureShortDisplaySkip`、`\LectureMathBaseline` 和 `\LectureMathGap` 在导言区集中覆盖。标题格式可用 `\ctexset` 调整。图注及辅助文字的基线由 `\LectureCaptionLeading` 控制。

页眉优先同时显示两端并留一字间隙。若放不下，保留完整章名或节名。单独的章名或节名仍过宽时保留讲义名，若两端各自都过宽则只留横线。首次回退在日志中提示。优先设置 `\renewcommand{\LectureRunningTitle}{讲义简称}`，必要时用 `\renewcommand{\LectureRunningUnit}{本章简称}` 只覆盖右侧，并在下一章恢复 `\renewcommand{\LectureRunningUnit}{\nouppercase{\leftmark}}`。正文、目录与书签保留完整题意。

沿用自定字体时用 `keepfonts`，需要时重定义 `\LectureNoteFamily` 指定说明字体。数学变量、矢量、矩阵、微分、算符及单位采用统一约定。调整字体后重查字重、混排、公式盒高与分页。
