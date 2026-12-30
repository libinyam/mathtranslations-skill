# 审阅清单

分三遍单独做。合并进行会诱使审阅者注意到中文是否流畅，却漏掉数学或结构上的缺陷。

关闭某一条之前，先加载该条指定的专项技能。对照表在根目录的 `SKILL.md` 里。某个技能中出现、但该技能的 `scripts/` 目录里没有的名字，是书籍项目里的可选工具：只有该项目已经有它时才用。本仓库不需要它。不要另造替代品。

## 第 1 遍：中文与术语

- [ ] 中文自然、简洁，适合数学写作。
- [ ] 没有遗漏任何源文句、标题、图题、脚注或列表项。整本书的，先在 `skills/latex-translation-fidelity-audit` 里跑结构检查（章节对应、裸交叉引用、未译标题），再跑散文检查。
- [ ] 术语与项目术语表和当前权威用法一致。
- [ ] 代词和省略的主语不产生歧义。
- [ ] 逻辑连接词保持原有分量。
- [ ] 专有名词、音译名、缩略语和大小写写法稳定。
- [ ] 标点与间距一致。
- [ ] 中文双引号用 TeX 连字（开头两个重音符，结尾两个直撇号），不用 Unicode 弯引号。
- [ ] 选用 MathTranslations 模板时，中文散文句子以 ASCII `.` 结尾，首次出现的术语使用唯一的 `\newterm` 键。
- [ ] 译者的增补与源文内容有明显的区分。

## 第 2 遍：数学与结构

- [ ] 每个定义都保留了被定义的对象及其适用范围。
- [ ] 每个假设、结论、量词、否定和唯一性断言都与源文一致。
- [ ] 公式符号、指标、极限、符号、定界符和公式顺序与源 PDF 一致。数字本身存疑时，加载 `skills/latex-eq-numbering-audit`。OCR 可能在公式进入 TeX 之前就已损毁它时，加载 `skills/latex-ocr-math-defect-audit` 并依据页面图像判断。
- [ ] 定理类环境的类型和证明的边界都得到保留。
- [ ] 章节层级、列表、示例、习题、图和表齐全，且顺序正确。
- [ ] 每个箭头与节点的数学图都用 `tikzcd` 重建；节点、标注、方向、箭头样式和交换性与源文一致。加载 `skills/latex-array-diagram-audit`，用于把 `array` 图或已有的 `tikzcd` 与原页核对。
- [ ] 其余图件遵循模板优先级：以 400 DPI 从干净的矢量源 PDF 用 `pymupdf` 重新渲染并自动裁剪（清晰度优先），简单图件用普通 TikZ。
- [ ] 行间公式使用 `align` 系列环境，且没有相邻的 `\[ \]` 块；有序列表用 `enumerate`，绝不手写编号。行间公式包裹过多或对齐失真时，加载 `skills/latex-display-layout-audit`。那一遍不得改动公式编号。
- [ ] 标签唯一，所有引用都指向预期对象。加载 `skills/mathtranslation-hardref` 把硬编码编号改成链接。当前 `mathtranslation.cls` 是 ctexbook v3.x；除非所提供的类定义了那些宏，否则不要套用旧的 ctexart `\thmref` 转换器。印出的编号是 `\newlabel` 的第 1 个字段，不是第 4 个字段里的 hyperref 锚点（`latex-translation-fidelity-audit`）。
- [ ] 引用键和定位符与源文一致。
- [ ] 疑似源文错误被记录下来，而不是被悄悄改动。

## 第 3 遍：构建与目视比对

- [ ] 完整构建从干净状态或有据可查的状态出发并成功。对 `mathtranslation.cls`（ctexbook v3.x）而言是 XeLaTeX，不是 pdfLaTeX：`xelatex → xelatex → biber → xelatex → xelatex`。存在 `.idx` 时，`texindy`（带 `LC_ALL=C`）紧接在最后一次 `xelatex` 之前运行。判定看最后一次日志。`tools/build.sh` 是书籍项目的可选构建驱动脚本。只有当项目已经有它且它执行这一序列时，才用 `bash tools/build.sh full`。本仓库不包含该脚本，也不需要它。不要另造替代品。否则从 `PATH` 或 `TEXLIVE_BIN` 调用引擎，或使用 `skills/mathtranslation-build-verify/scripts/build_and_check.py`（在缺少 `tools/build.sh` 时）。改动模板或 `main.tex` 之后已清理辅助文件。日志陷阱加载 `skills/mathtranslation-build-verify`（同时关注 `^!` 和 `file.tex:line:` 两种模式，以及日志读的是哪个 `.ind`）。
- [ ] 参考文献、索引、术语表和交叉引用都已解析；没有未定义的引用或文献引用，没有 `LaTeX Error`，没有缺失的图，日志里没有重跑警告。
- [ ] 审计脚本没有报告无法解释的错误或警告（`--profile mathtranslations --strict`）。
- [ ] 显示编号已通过从编译好的 PDF 中提取文本核验：定义 `X.M.K`，定理/问题/图 `X.Y` 与原书一致；没有多余的三级编号。
- [ ] 生成的 PDF 已与源 PDF 逐页或逐节比对。
- [ ] 行间公式、表、图、图题、脚注和分页都清晰可读且未被裁切。OCR 重排的，加载 `skills/latex-footnote-fidelity-audit`，要求每条记录在案的注释都进入 PDF。测量本书的印刷页码偏移；不要沿用 16 或 18。
- [ ] 每个 `tikzcd` 图编译后没有重叠、裁切、标注缺失或箭头指向错误节点。
- [ ] 字体包含所需的中文和数学字形。
- [ ] 影响阅读的 overfull box、不良断行、孤行和孤字都已复查。
- [ ] 链接和书签指向正确目标。加载 `skills/latex-bookmark-anchor-audit`，用于检查加星标题加 `\addcontentsline` 时是否借用了锚点。`\phantomsection` 放在加星标题之后，不在之前。`math-pdf-bookmark` 和 `pdf-scanned-ocr-bookmark` 用于给一批已有的 PDF 加书签。这些技能提到的任何批量或流水线文件名都是书籍项目里的可选工具：只有该项目已经有它时才用。本仓库不包含这些文件，也不需要它们。不要另造替代品。
- [ ] `biblatex` 只由文档类加载——`main.tex` 里没有手写的 `\usepackage{biblatex}`（会造成选项冲突）。
- [ ] MathTranslations 的长证明链接与环境一一配对。
- [ ] MathTranslations 的习题和答案前缀保持源文顺序，并能跳转到对应的目标。
- [ ] 封面默认不插入数译标识。封面元信息里不再有示例标题、作者、译者、模型、版本或日期值，且 `\Translator 翻译及重排` 署名行紧接在出版者行下方。
- [ ] `\makecover`、`\makecontents`、`\makebibliography` 和 `\printterminology` 各自按要求调用；`\printterminology` 是文档的最后内容。

## 完成记录

记录：

- 审阅范围；
- 使用的源版本与文件；
- 编译命令与结果；
- 查阅的外部术语资源的日期或版本；
- 尚未解决的歧义和已知的版面差异；
- 任何有意偏离源文之处。
