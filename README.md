# TileSight MUSA 性能分析工具

适用平台为摩尔线程 MTT S5000（MP31）。使用统一入口 `python scripts/analyze.py`。包内包含静态建模、采样估算、MCU 联合分析、Tile 采集结果读取及报告导出。各功能共用同一套源码和 S5000 参数。

## 并入项目

将整个 `TileSight_MUSA/` 目录放入目标项目，例如 `tools/TileSight_MUSA/`。提交解压后的目录及其内容，保留 `.gitattributes`、`SOURCE.sha256`、`LICENSE` 和 `LICENSE.TileSight`。不要把多个项目的 `scripts/` 和 `tests/` 目录合并。以下命令均在本工具根目录运行。

## 环境

- Python 3.10 及以上，建议使用已有的 Python 3.12 MUSA 环境。NumPy 和 SciPy 由环境提供，依赖名列在 `requirements.txt`。
- 解析 TileLang 算子需要能导入 `tilelang` 的 TileLang-MUSA 环境。S5000 参考环境使用 TileLang-MUSA 0.1.12+musa.5、MUSA SDK 5.2 和 MCC 5.2.0。完整编译分析需要 MCC，可通过 PATH 或 MUSA_MCC 指定。不要覆盖已有的厂商编译环境。
- 直接使用附带的 GEMM 样例不需要 TileOPs。自定义算子若导入 TileOPs、PyTorch 或其他组件，需要运行环境提供相应组件。
- pytest 只用于回归测试。旧模型的可选拓扑交叉验证函数使用 NetworkX，日常统一入口无需调用该函数。
- 工具从本目录加载模型，不需要原仓库、Git 历史或额外安装同名 TileSight 包。请用新进程运行，只加载可信的 Python 算子文件。

## 接收自检

先检查 105 个源码、配置和样例文件的摘要，再运行采样示例。

```bash
python verify_source.py
python scripts/analyze.py topk_topp --batch 72 --vocab 98304 --dtype float32
```

上述输入的 `logical_io_us` 约为 35.3898 微秒。该值只表示逻辑读写耗时。`activity_required` 表示还需要匹配的场景数据才能计算完整耗时。

在 MUSA 编译环境中执行静态分析，每次指定新的输出目录。

```bash
python scripts/analyze.py workloads/gemm_4096_tilelang.py:make_prim_func --out results/gemm4096
```

打开 `report.html` 查阅瓶颈，在 `report.json` 中读取 `estimate.predicted_s`（秒），在 `tables/` 和 `trace.perfetto.json` 中查阅明细。只有入口正常结束且报告生成后，才算完成该环境的端到端自检。

## 有实测数据时

以下命令中的路径需要替换为同一次测试的真实文件。MCU 日志旁需有同名的 `.mcu-rep` 文件，内核标识清单按采集顺序排列。计时文件可选，仅用于误差比较。

```bash
python scripts/analyze.py kernel.py:make_kernel --out results/joint --mcu-log run.log --manifest identities.json --timing timing.json
```

静态预测保留在原报告中。联合预测见 `evidence.json` 的 `mcu.joint_us`（微秒）。已有 Tile 级会话可用 `--tiles` 指定。采集需使用外部工具完成。本包不附驱动、编译器、算子库、采集器、计数器日志或实测报告。

## 回归与维护

```bash
python -m pytest -q -rs tests
```

缺少 TileLang-MUSA 或 MCC 时，请核对跳过项，不应将其计为通过。回归用的少量固定数据位于 `tests/fixtures/`。采样配置保留匹配内核与校准数据所需的版本标识。

交接版的入口只加载本目录的 `tilesight/`，架构导出限定为 S5000。入口报告使用 `tilesight_source_sha256` 标记当前源码清单，代替原先绑定 Git 的 `tilesight_commit`，读取旧字段的下游程序需同步调整。模型计算公式与校准系数沿用原实现。

`verify_source.py` 核对 `tilesight/`、`scripts/` 和 `workloads/` 的 Python 与 JSON 文件。首次接收时若校验失败，应先核查文件缺失或内容差异。维护者确认有意修改源码后可用 `python verify_source.py --refresh` 重建清单，重新运行测试并一并提交新清单。文件摘要用于检查一致性，不能证明发布者身份。

保留原项目根目录许可证（`LICENSE`）及 TileSight 组件的 MIT 许可与版权声明（`LICENSE.TileSight`）。并入其他项目时请由项目维护者确认许可安排。

## 致谢

感谢以下社区、团队对本项目的支持：

- [tile-ai 社区](https://github.com/tile-ai/) 提供指导和支持。
- [TileSight](https://github.com/tile-ai/TileSight) 提供重要参考。
- 摩尔线程团队为开源项目提供技术支持。
