# 翻译工作流

新的数学翻译项目，或新增一个大章节，用这份工作流。按项目调整颗粒度，不要把每件活儿都塞进同样数量的文件和同样多的批次。

## 1. 盘点输入

定位并分类：

- 出版 PDF 原书；
- 可编辑的 TeX 与参考文献源文件；
- 图、表、示意图和外部数据；
- 自定义文档类、宏包、字体和宏；
- 已有的中文译稿或术语表；
- 构建命令和预期的引擎。

翻译前先记录缺口。没有 TeX 的 PDF 原书可能要靠仔细转录或 OCR。只有 TeX、没有出版 PDF，则无法支撑可靠的可视比对。

## 2. 确定证据优先级

证据冲突时，内容按下面的默认顺序取：

1. 出版 PDF 原书决定可见的数学内容；
2. 源 TeX 决定确切标记、标签、引用键和宏的意图；
3. 用户要求更正时，取勘误表或权威的后续版本；
4. OCR、HTML、笔记或副本只作辅助证据。

不要默默合并不同版本。已知时记录所用的版本、修订号或日期。

排版另有权威来源。用户选择 MathTranslations 模板时，它的 TeX 决定版面、字体、语义环境、链接和术语索引的机制。源内容仍然决定译文说什么，以及显示对象如何编号。

## 3. 新建项目或沿用现有项目

对已有项目，先在可能的情况下编译一份未改动的基线。除非本地约定妨碍正确结果，否则保留它们。

新项目：

- 查看 <https://mathtranslations.org/guide/> 上链接的当前资源。采用其中的最新官方模板时，先检查压缩包。默认新建译本时，不要把官方模板里的数译标识复制进项目；
- 使用 MathTranslations 模板时，阅读
  [mathtranslations-template.md](mathtranslations-template.md)，保留一份未改动的副本，
  并把未改动的模板编译成基线；
- 用户没有提供模板文件时，复制技能自带的
  `assets/mathtranslations-translation-template.tex`
  作为 ctexart 模板，或用书籍项目的 `mathtranslation.cls`
  作为 ctexbook 类（该类文件不在本仓库内），或按指南采用最新官方模板。
  默认不要往封面加数译标识。官方模板若自带该标识，只改项目副本，去掉或关掉封面图；
  不要改官方压缩包，也不要把官方类文件收进本仓库。
  数译标识不算可保留的项目封面图。只有用户明确要求保留某个非数译封面图时，才保留那一张；
- 否则按环境选择支持 Unicode 的中文 TeX 配置；
- 源素材与生成的构建产物分开存放；
- 建立可重复的完整构建，定义见下一节。对
  `mathtranslation.cls` 是 XeLaTeX，不是 pdfLaTeX。`tools/build.sh` 是
  可选项：只有书籍项目已有它、且它执行的是那个序列时才用。本仓库不包含它，也不需要它。
  不要另造替代品；
- 先做一个最小样例，含中文散文、公式、定理环境、交叉引用、参考文献和一张图，再扩大规模。

不要在未核对许可证和版本的情况下把远程术语导出搬进仓库。随仓库附带的 MathTranslations 模板采用 MIT 许可；有用户提供的更新版模板时优先用它。

推荐的抽取路径是：PDF 原书 → MinerU 或其他解析器，再以 Markdown 作为工作草稿，然后翻译并重新组装为 LaTeX。抽取结果的优先级永远低于 PDF 原书。

## 4. 建立术语

建立项目术语表，至少包含：

| 源术语 | 首选中文 | 语境或例外 | 依据 |
|---|---|---|---|
| compact | 紧 | 拓扑义；不是日常说法里的「compact」 | 现有术语表/教材 |

把当前的 MathTranslations 术语页面当作一份参考，再查该领域既有的中文文献和本地语境。只有经过深思、且有记录的取舍，术语表才优先。

新术语或有争议的术语：

1. 确定它所属的数学分支和确切含义；
2. 查邻近的定义和用法；
3. 比对既有的中文来源；
4. 选定一个译法，并记录其他译法或例外；
5. 在项目里搜索不一致的变体。

符号、音译、大小写和专有构造保持一致。含义随语境变化时，不要机械地套用译名。

使用 MathTranslations 模板时，第一次正式出现用
`\newterm{stable-key}{中文术语}{English term}` 编码，之后正常写中文术语。`\termcn` 只留给不应生成索引条目的强调。

## 5. 按可审阅单元翻译

以一个完整单元为单位推进，比如一节或一个小节：

1. 映射标题、环境、标签、参考文献、图和脚注；
2. 翻译散文，同时保留全部数学依赖关系；
3. 编译这个单元；
4. 与对应的原书页面比对；
5. 更新术语表和问题日志；
6. 提交或存一个干净状态，再往下走。

单元要足够小，好让漏掉的段落、错位的公式或断掉的引用能很快定位。

## 6. 处理特殊内容

### 定义、定理与证明

保留环境类型、编号行为、假设、结论和证明的边界。不要把非正式的论断升级成定理，也不要补写被省略的论证。

### 公式

行间与行内的区别有含义时，要保留。保留对齐、标号、cases 环境、标点，以及与上下文语句的语法衔接。
逐个核对符号、下标、上标、定界符和量词。使用 MathTranslations 模板时，行间公式排进
`align`、`aligned` 或 `align*` 环境，绝不把多个 `\[ \]` 块并排放置。
需要核对编号本身与原文是否一致时，加载 `skills/latex-eq-numbering-audit/SKILL.md`；换行有问题、而编号必须保持不变时，加载 `skills/latex-display-layout-audit/SKILL.md`。公式是从 OCR 抄来且看起来有错时，加载
`skills/latex-ocr-math-defect-audit/SKILL.md`；此时以页面图像为准，不以 OCR 文本为准。

### 图与表

遵循模板的图优先级：当原书 PDF 是干净的矢量 PDF 时，用 `pymupdf` 以 400 DPI 重新渲染图区域并自动裁切，作为首选素材（清晰度完美，没有栅格模糊）；简单图形用普通 TikZ 重绘；箭头与节点组成的图用 `tikz-cd` 重建（绝不用截图）。`tools/figcrop.py` 和 `tools/rewire_figures.py` 是书籍项目的可选辅助脚本。只有该项目已有它们时才用：定位每个 `Fig. N.M` 图注，裁切到 `images/fig/fig-X-Y.png`，并重新指向 `\includegraphics`（先备份 `chapters/`）。本仓库不包含这些脚本，也不需要它们。不要另造替代品。若它们不存在，自己用 `pymupdf` 裁切并重设图片指向。翻译图注和表格文字时不要改动数据。保留标签和交叉引用。素材缺失时，用明确的占位并报告，不要自己编一个替代品。可能箭头、行序不对，或本该是 `array` 却应改成 `tikzcd` 的示意图，加载 `skills/latex-array-diagram-audit/SKILL.md`。

用 `tikz-cd` 重建交换图、态射图、范畴图、精确图列，以及拉回图或推出图的正方形。匹配原图的节点排布、箭头方向、箭头样式、标签和交换性。

记录每一幅无法遵循上述优先级的图，例如照片或 TikZ 无法忠实表达的自由图形。

### 参考文献

保留引用键和文献著录信息。只有项目有统一规定时才翻译标题。不得编造无法核实的元数据。

### 前后置内容

按项目范围翻译书名页、前言、附录、索引、致谢和许可声明。法律文本和署名信息保持忠实。

MathTranslations 封面上，替换掉全部示例元数据：中文书名与英文书名、作者、版本、出版者、出版年、译者、模型和更新日期。`\Translator 翻译及重排` 这一署名行紧跟在出版者行下面。术语索引放在参考文献之后、所有其他内容之后。

## 7. 记录不确定项

维护一份简短的问题日志，用于：

- 疑似原书错误；
- 术语争议；
- 辨不清或缺失的原书内容；
- 版本差异；
- 尚未落实的交叉引用或参考文献；
- 可能改变理解的版面差异。

把观察到的事实与建议的修法分开。这样编辑决定可以复核，也能防止悄悄偏离原书。

## 完整构建

对 `mathtranslation.cls` 项目（ctexbook v3.x），完整构建是 XeLaTeX，不是 pdfLaTeX：

```text
xelatex → xelatex → biber → xelatex → xelatex
```

项目会写出 `.idx` 时，在最后一次 `xelatex` 之前立即插入 `texindy`，并带上 `LC_ALL=C`、`LANG=C` 和 `LC_CTYPE=C`：

```text
xelatex → xelatex → biber → xelatex → texindy → xelatex
```

以最后一次 `xelatex` 的日志为准。只跑一遍 `xelatex`，或用 `pdflatex`，都不算完整构建。`.idx` 存在时跳过 `texindy` 不会报错；LaTeX 会复用上一次的 `.ind`，索引页码就过时了。

改动文档类或 `main.tex` 之后，第一遍编译前删掉过期的 `*.aux`、`*.toc`、`*.out`、`*.bbl`、`*.bcf`、`*.run.xml`（索引要重新生成时，还要删掉过期的 `*.ind`）。

`tools/build.sh` 是书籍项目的可选构建驱动脚本。项目里已经有 `bash tools/build.sh full`、且它执行的是上述序列时，就读它并用它。本仓库不包含这个脚本，也不需要它。不要另造替代品。否则从 `PATH` 调用 `xelatex`、`biber` 和 `texindy`，或把 `TEXLIVE_BIN` 设为 TeX Live 的 `bin` 目录。`tools/build.sh` 缺失时用
`skills/mathtranslation-build-verify/scripts/build_and_check.py` 兜底：它跑这个序列并汇总日志。它不能替代项目已有的驱动脚本，也不附带 `mathtranslation.cls`。

根 `SKILL.md` 和 [review-checklist.md](review-checklist.md) 所说的完整构建，就是同一个序列。加载
`skills/mathtranslation-build-verify/SKILL.md` 查看日志陷阱（两种错误模式、日志实际读入的 `.ind` 文件名、非 ASCII 的 `-output-directory` 失败、`texindy` 的 locale）。

## 印刷页码与 PDF 页码

不要套用另一本书的页偏移。

1. 用 PyMuPDF 打开 PDF。
2. 在一个正文页上，从页眉或页脚读出印刷页码 `F`。
3. 设该页的 0-based 索引为 `I`。在公式编号脚本所用的约定里，`folio = I - offset`，所以 `offset = I - F`。
4. 换另一个正文页重复。如果两个偏移不同，说明映射不是一个常数（前置部分、插页、空白页）。建一张表。
5. 罗马数字编号的前置部分不适用阿拉伯数字的偏移。

实测值，不是默认值：某本扫描版分析书 `offset = 16`（索引 322 对应印刷页码 306）。某本代数译本对译文用印刷页码 = PDF 页码 − 18，对原书用 − 21。重新实测。

## 8. 运行专项审计

交付之前，加载与缺陷对应的技能。根 `SKILL.md` 里的表就是这张地图。在这份工作流里，惯常顺序是：

1. `latex-translation-fidelity-audit`——缺节和裸露的交叉引用，在润色散文之前做。
2. `latex-eq-numbering-audit`，以及单独进行的
   `latex-display-layout-audit`——先编号，再处理不得改动编号的换行。
3. 示意图用 `latex-array-diagram-audit`；OCR 注释及其中的数学内容，先用 `latex-footnote-fidelity-audit`，
   再用 `latex-ocr-math-defect-audit`。
4. 硬编码的引用用 `mathtranslation-hardref`。先读清项目实际用的是哪个类：当前的 `mathtranslation.cls` 是 ctexbook v3.x，
   不是 ctexart 包装。
5. 书签或目录条目跳错位置时用 `latex-bookmark-anchor-audit`。
   `\phantomsection` 的顺序属于该技能的一部分。
6. 完整构建和查看 PDF 用 `mathtranslation-build-verify`。
7. 只有把 v1.x / ctexart 模板迁到 v3.x 类时才用 `mathtranslation-cls-v31-upgrade`。

`math-pdf-bookmark` 和 `pdf-scanned-ocr-bookmark` 适用于一个存放已有 PDF 的目录，不适用于编译本译稿。那两个技能提到的批处理或流水线文件名是书籍项目的可选工具：只有该项目已有它时才用。本仓库不包含这些文件，也不需要它们。不要另造替代品。

## 9. 交付

完成的交付物应包含：可编辑的项目、工具链允许时生成的 PDF、项目里已有的构建说明、项目术语表，以及一份简明的未决问题清单。只核对了源文本或编译日志时，不要声称已完成完整的 PDF 比对。
