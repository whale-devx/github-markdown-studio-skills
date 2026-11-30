# GitHub Markdown Studio

[English](README.md) · [ไทย](README.th.md) · **简体中文**

把仓库中的 Markdown 写成读者能照着操作的文档。这个技能可以编写新手指南、审查 README、整理运维手册，并在原文变动后找出需要同步的译文。

![左边的 Markdown 标题、列表和链接在右边显示为排版后的文档。](examples/assets/markdown-preview.zh-CN.svg)

## 安装并试用

从 GitHub 安装：

```bash
npx skills add whale-devx/github-markdown-studio-skills --skill github-markdown-studio
```

在本地开发时，可以从仓库根目录安装：

```bash
npx skills add . --skill github-markdown-studio
```

用 `-g` 安装到用户范围，或用 `-a <agent-id>` 选择智能体。安装后，在智能体中打开这个仓库并提问：“用 github-markdown-studio 审查 README.md。第一次安装的人会在哪一步遇到困难？” [安装指南](docs/PORTABILITY.md) · [Skills CLI 命令](https://github.com/vercel-labs/skills/blob/main/docs/commands.md)

## 根据宿主能力选择做法

兼容 Agent Skills 的宿主可以读取同一份 `SKILL.md`。实际可用的 Python、浏览器、网络和图像工具取决于宿主。需要 AI 插画时，宿主必须提供图像工具；内置 SVG 生成器用于绘制可复现的结构图。各宿主的安装与激活需要分别验证。[兼容性说明](skills/github-markdown-studio/references/agent-portability.md)

运行下列命令可根据提供的能力清单查看可行方案。该工具只读取清单，不会探测宿主或执行任务。

```bash
python skills/github-markdown-studio/scripts/capability_plan.py --input examples/host-capabilities.json
```

## 描述读者和任务

```text
使用 github-markdown-studio 改进 docs/，让新贡献者能完成第一次安装。
保留已核实的信息和品牌素材。提供英文、泰文和简体中文版。
只有图示能解释具体步骤时才添加，检查明暗主题的可读性。
列出实际验证的步骤和未验证的部分。编辑范围限于文档。
```

选择 `audit` 只做审查，选择 `create` 编写新文档，选择 `improve` 改进现有文档，或用 `sync` 同步译文。可以指定单个文件、目录或整个仓库。

## 文档、图示与验证

| 任务 | 做法 |
| --- | --- |
| 为不同读者写作 | 按指南、参考资料、架构说明、运维手册或变更日志的用途组织信息 |
| 解释复杂步骤 | 选择 Mermaid、可复现的 SVG，或使用宿主的插画工具；检查明暗主题 |
| 同步译文 | 维护术语和语言导航，检测原文或译文变动，并核对可执行示例 |
| 核实结果 | 在本地检查文档结构和链接；单独检查实际渲染、操作步骤和译文含义 |

格式指南涵盖表格、折叠区块、代码块、图示、数学公式、自动链接、附件、任务列表、代码永久链接和工作流关键词。图示示例包括 Mermaid、GeoJSON、TopoJSON 和 ASCII STL。审查器用 `--surface` 和 `--pr-target` 区分仓库文件与会话中的文本。[格式指南](skills/github-markdown-studio/references/advanced-formatting.md) · [英文示例](examples/advanced-formatting.en.md) · [泰文示例](examples/advanced-formatting.th.md) · [验证范围](skills/github-markdown-studio/assets/formatting-coverage.json)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="examples/assets/workflow.zh-CN.dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="examples/assets/workflow.zh-CN.light.svg">
  <img src="examples/assets/workflow.zh-CN.light.svg" alt="理解原始资料、选择图示、适配主题与语言，再核对结果。" width="640">
</picture>

先查看源文档和读者任务，再选择图示、调整主题和语言，最后记录验证结果。可查看使用同一流程生成的明暗主题图。[图示示例](examples/README.md) · [图示源数据](examples/workflow.json)

## 离线工具

技能说明可以独立使用。可选脚本需要 Python 3.10 或更新版本，审查器另需安装依赖。在仓库根目录运行：

```bash
python -m pip install -r skills/github-markdown-studio/scripts/requirements.txt
python skills/github-markdown-studio/scripts/audit.py . --translations i18n-manifest.json --strict
python -m unittest discover -s tests -v
```

为图示规范中的每种语言生成明暗主题：

```bash
python skills/github-markdown-studio/scripts/render_diagram.py examples/workflow.json --output /tmp/studio-assets
```

覆盖现有输出需要显式添加 `--force`。本地审查不能代替实际运行快速入门或检查 GitHub 的渲染结果。要检查外部链接，可先离线预览 URL，再选择需要匿名 HTTPS 检查的页面。[工具用法](docs/usage.md) · [外部链接检查](skills/github-markdown-studio/references/verification.md#check-selected-external-pages)

## 项目资料

[技能说明](skills/github-markdown-studio/SKILL.md) · [架构](docs/architecture.md) · [验证记录](docs/validation.md) · [路线图](docs/roadmap.md) · [贡献指南](CONTRIBUTING.md)

本项目采用 MIT 许可证。编辑其他仓库时，应保留其品牌素材并遵守原有许可条款。[许可证](LICENSE)
