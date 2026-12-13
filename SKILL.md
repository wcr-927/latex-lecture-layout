---
name: latex-lecture-layout
description: 将教材、论文讲解、聊天或已有 LaTeX 工程排成理科讲义。默认保真迁移原稿的标题、推导、强调和图文关系，使用 XeLaTeX 编译并对照原稿与实页验收。
---

# 理科 LaTeX 讲义排版

1. **定范围，读原稿。** 默认保留既有措辞、知识结构、论证次序、数学含义与有效强调。通读本次范围，确认源稿、图源、参考版及可引用编号。局部修订只检查相关内容及同类位置。编辑权限见[结构与教学语义](references/structure-and-semantics.md)。
2. **先认内容，再定表现。** 按原稿列出题名、父项与统领范围。按论证功能把连续解释排成自然段，给关键提问和转折留下停顿。再定标题的视觉层次、组织性编号及导航。记下改变原层级、题义或教学作用的例外及依据。
3. **试排连续页面。** 沿用指定模板；新工程可从[最小模板](assets/main.tex)和[共享样式](assets/lecture.sty)起步。根据[版式用法](references/layout-profile.md)处理标题、公式、图表和分页，用[综合样例](assets/specimen.pdf)及其[源码](assets/specimen.tex)核对基础风格。试读相邻页面。遇到短题干、连续框式、图注短尾或自测跨页时，对照[排版实例](references/examples.md)选择做法。
4. **验收与交付。** 按[迁移与核验](references/migration-and-audit.md)从原稿逐项查到正文，另查目录、书签及落点。稳定编译，运行[检查脚本](scripts/check_lecture.py)并用 `--review-layout` 定位短尾行与跨页自测。逐页渲染，在实际阅读尺寸复查页眉、编号、推导和分页。交付成品和可干净重编的源码，说明重要处理与未决处。
