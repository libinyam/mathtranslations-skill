# 审计报告：核的泛性质示例

日期：2027-01-02。自动检查不能替代数学审校。

本次重编是因为源稿与译稿里有一句数学表述不对：原先把「分解映射的唯一性」写成与「下图交换」等价。交换图表述的是分解关系 \(\iota\circ\overline{\psi}=\psi\) 本身；唯一性是另外的断言。现已改为：英文 “This factorization is expressed by the commutativity of the diagram”，中文「这一分解关系即下图交换」。

## 环境

- XeTeX：`XeTeX 3.141592653-2.6-0.999995 (TeX Live 2023/Debian)`
- 中文字体：TeX Live 自带 Fandol（Song / Kai / Fang / Hei）
- 英文字体：CMU Serif OpenType（`cmunrm.otf` 及粗体、斜体）
- 引擎：源稿与译稿都用 XeLaTeX，不用 pdfLaTeX
- 译稿模板：仓库附带 ctexart 模板的项目副本 `translation/main.tex`，不依赖 `mathtranslation.cls`

## 实际执行的命令与结果

在仓库根目录 `/agent/repos/mathtranslations-skill`。

### 英文源稿

```bash
cd examples/kernel-universal-property/source
xelatex -interaction=nonstopmode -file-line-error kernel-universal-property.tex
xelatex -interaction=nonstopmode -file-line-error kernel-universal-property.tex
```

第二次 `xelatex` 退出码 0。最后日志含 `Output written on kernel-universal-property.pdf (2 pages).` 未出现 `Overfull`、`Missing character`、未定义引用。

`python scripts/audit_latex.py examples/kernel-universal-property/source`：`Audit complete: 0 error(s), 0 warning(s).` 退出码 0。

### 中文译稿构建

```bash
python skills/mathtranslation-build-verify/scripts/build_and_check.py \
  examples/kernel-universal-property/translation
```

退出码 0。判定如下（本次运行没有 `.bcf`，因此没有 `biber` 步骤）：

```text
  xelatex-1             : 0
  xelatex-2             : 0
  xelatex-3             : 0
  xelatex-final         : 0
  ! errors              : 0
  file:line errors      : 0
  Undefined control     : 0
  Missing character     : 0
  Font shape undefined  : 0
  multiply-defined      : 0
  undefined ref         : 0
  undefined citation    : 0
  Overfull \hbox        : 0
  Overfull \vbox        : 0
  pages                 : ['5']
  return codes          : [0, 0, 0, 0]
  log                   : ok
  pdf                   : ok
  VERDICT               : CLEAN
```

最后一次日志：`Output written on main.pdf (5 pages).`

### 译稿审计

```bash
python scripts/audit_latex.py examples/kernel-universal-property/translation --strict
python scripts/audit_latex.py examples/kernel-universal-property/translation \
  --profile mathtranslations --strict
```

两次都是 `Audit complete: 0 error(s), 0 warning(s).`，退出码都是 0。

## PDF 文本中的编号与改正后的句子

`pdftotext -layout` 抽出的印出编号：

| 对象 | 源 PDF | 译稿 PDF |
| --- | --- | --- |
| 定义 | Definition 1.1.1 | 定义 1.1.1 |
| 定理 | Theorem 1.1.1 | 定理 1.1.1 |
| 引理 | Lemma 1.1.1 | 引理 1.1.1 |
| 公式 | (1)、(2)、(3) | (1)、(2)、(3) |

交叉引用在源 PDF 中印成 Definition 1.1.1、equation (1)、Theorem 1.1.1、Lemma 1.1.1；在译稿中印成定义 1.1.1、式 (1)、定理 1.1.1、引理 1.1.1。没有 `??`。

`pdftotext` 抽出的正文：

- 源 PDF 含 “This factorization is expressed by the commutativity of the diagram”，不再含 “The uniqueness is equivalent to the commutativity of the diagram”。
- 译稿 PDF 含「这一分解关系即下图交换」，不再含「唯一性等价于下图交换」。

源稿仍是 2 页，译稿仍是 5 页；对照图仍取源 PDF 第 1 页与译稿 PDF 第 4 页。

## 目视复核范围

渲染后看过这些页面：

- 源 PDF 第 1–2 页：标题、摘要、目录、定义、定理、交换图、脚注、两段证明、引理
- 译稿 PDF 第 1 页封面：无标识图，元数据已换成示例标题
- 译稿第 2 页译者说明、第 3 页目录
- 译稿第 4 页正文：定义 1.1.1、定理 1.1.1、公式 (1)–(3)、`tikz-cd` 图、脚注、证明与引理
- 译稿第 5 页术语索引：`核 / kernel / 1`
- 并排对照图 `source-vs-translation.png`：左为源 PDF 第 1 页，右为译稿正文页。两边都能看到改正后的句子，版面与分页没有错位。

交换图两边都是 `K --ψ→ G`、竖直箭头 `\overline{ψ}`、`ker φ --ι→ G`。

未做的事：没有把每一页按印刷品标准做逐字校对以外的第三方审稿；也没有在 TeX Live 以外的发行版上重编。编译通过和脚本通过，都不表示数学内容已经审完。
