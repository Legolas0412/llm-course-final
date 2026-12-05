# 工程制图案例与五分钟 PPT 构想

> 2026-12-06 按工程制图实验重构版论文修订。原稿中“有 / 无 Harness 控制变量对照实验”和“现场输入两张视图自动生成第三视图”的设想已放弃：论文结果是同一任务的前后修订记录，项目里也没有通用的自动补图系统。成品见 `deliverables/汇报PPT-大语言模型Harness-程启航.pptx`，由 `experiments/presentation/build_pptx.py` 从论文 DOCX 中的图生成。

## 1 口径

- 与论文一致：0/3 → 3/3 是同一任务的前后修订记录，不是独立随机实验；Harness 条件包含使用者反馈、工具支持和验收门槛，不能解释为模型能力或全自动成功率提升。
- 不出现 Token、耗时、费用的比较。
- 只用三道真实题的题图、最终答案、三维模型和交互页面截图，不画“无 Harness 输出”的示意图。

## 2 结构（8 页，约 5 分钟）

| 页 | 内容 | 时长 |
| --- | --- | --- |
| 1 | 题目、作者、研究问题 | 25 秒 |
| 2 | 工程制图的依赖链；Harness 是什么、价值在于发现→定位→记录→修订 | 35 秒 |
| 3 | 九步统一验收流程（论文图 1）；题图优先、构形优先；三层交付 | 45 秒 |
| 4 | 案例一 相贯线：原题、最终答案、拖拽取点页；首次问题 / 修订 | 35 秒 |
| 5 | 案例二 组合体左视图：原题、完整三视图、三维四视图；本题不需要拖拽 | 35 秒 |
| 6 | 案例三 正五棱柱：原题、三视图答案、三点拖拽页 | 35 秒 |
| 7 | 结果表、三类错误与出错阶段、必须说明的限定 | 45 秒 |
| 8 | 现场演示（三个交互页面各一个动作）与结论 | 45 秒 |

每页讲稿写在 PPT 的备注里。

## 3 现场演示

用项目里现成的交互页面，不现场生成：

1. 案例一 `deliverables/engineering-drawing-case-01/`：运行 `start-interactive-viewer.ps1`，打开 `construction.html`，拖动俯视图上的 A 点。
2. 案例二 `deliverables/engineering-drawing-case-02/`：运行 `start-viewer.ps1`，依次点击主视、俯视、左视、轴测按钮。
3. 案例三 `deliverables/engineering-drawing-case-03/`：运行 `start-viewer.ps1`，拖动 A′、B′、C′。

页面打不开时，直接讲第 4–6 页的截图。

## 4 重新生成

```text
python3 experiments/presentation/build_pptx.py deliverables/小论文-大语言模型Harness-程启航-工程制图实验重构版.docx deliverables/汇报PPT-大语言模型Harness-程启航.pptx
```

正式版字体为微软雅黑。没有微软雅黑的电脑预览版面时，可设置环境变量 `PPT_FONT`（如 `Heiti SC`）另生成一份预览，不覆盖正式版。
