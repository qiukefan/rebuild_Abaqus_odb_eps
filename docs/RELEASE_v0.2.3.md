# Surface Mesh Rebuild v0.2.3

本版新增对**没有 U 位移场的合成 ODB** 的支持。这类 ODB 常见于按 Py / dT 汇总的分类结果库（如 `SDV1_DT250_by_Py.odb`）：每个分析步只有一帧、帧描述为空、只有标量场。Abaqus 据此导出的 EPS 会缺少状态块里的 `Increment … Step Time` 与 `Deformation Scale Factor` 两行，v0.2.2 会在读取标注阶段直接拒绝。v0.2.3 按未变形 1:1 重建，并把这一假设写进校验报告。

## 本版新增

- **无 U 场**：帧内没有 `U` 时位移按零读入，报告写 `displacements_source: "absent-U->zeros"`。
- **无 Step Time**：改为用 EPS 的 `Step:` 行定位分析步。该步只有一帧时无需填帧编号；多帧时须在“帧编号”指定，否则明确报错。
- **`not set` 标注**：`Deformation Scale Factor: not set`、空值、`n/a` 一律视为“无标注”，`Deformed Var: not set` 不再被当作变形变量。
- **步描述**：`Step: Py200, dT = 250 K, Py = 200.0 MPa` 自动截成 `Py200` 与 ODB 步名比对。
- **报告留痕**：`deformation.source` 写明 `assumed-undeformed (EPS has no Deformation Scale Factor)`。
- 模板 schema 升为 `surface-mesh-template-0.2.3`；v0.2.0 / v0.2.1 / v0.2.2 的 `.meshcache.json` 仍可交给本版校验。

## 行为不变的部分

有 `Increment N: Step Time = …` 与 `Deformation Scale Factor: …` 的正常 EPS 完全走原有严格流程：核对 Step、增量、时间容差与倍率，再做配准、三维遮挡和覆盖校验。模板重建仍只使用当前 EPS 的节点几何，不复制旧帧位移。

若 EPS 实际画的是**变形图**而 ODB 缺少 U，重建会按零位移配准，残差超过阈值即被拒绝，不会静默生成错误几何。

## 验证

- Python 公共单元测试 97 项通过（1 项按预期跳过）；前端 46 项 mock 测试通过。
- 真实文件（Abaqus 2024 / Windows 11）：
  - `SDV1_DT250_by_Py_SDV1_stepTime_200.eps`，空缓存 → 24.5 秒，替换 6923 条黑线，生成 1919 条可见边，配准 RMS 0.00026 pt、最大 0.00052 pt（阈值 0.003 / 0.01 pt）。
  - `stepTime_0.eps` / `stepTime_110.eps`（状态块为 `not set`）→ 17.6 / 20.2 秒，指标相同。
  - 用 v0.2.3 完整包在空缓存下重跑 `stepTime_110.eps` → 31.4 秒完成。
  - 模板模式复用新生成的 `.meshcache.json` → 9.6 秒完成。
  - Ghostscript 渲染对照：平均通道差 0.115/255，差异 >30 的像素占 0.15%（仅线条抗锯齿）。
- 本轮未重新做 Illustrator 原生 UI 导入验证；前端结论来自 mock 测试与既有 29.6.1 记录。

## 下载与升级

下载 **`SurfaceMeshRebuild-v0.2.3-windows-x64.zip`**，完整解压到新目录。GitHub 自动生成的 **Source code** 不含 Python 环境。

保持 JSX 与 `v0.2.3` 文件夹的相对位置，用 **`SurfaceMeshRebuild_v0.2.3.jsx`** 运行；不要与旧版后端混用。新版首次运行会重建自己的缓存目录 `SurfaceMeshRebuild/v0.2.3`，旧版缓存不复用，避免误判。

## 保留的功能与限制

- 只接受原始 Abaqus 单视图矢量 EPS；Illustrator 重保存的 EPS 仍不支持。
- 单网格实例，C3D20 / C3D20R 实体外表面；透视相机且配准必须通过。
- 合成 ODB 只能重建**未变形**几何；需要变形图时，必须在 ODB 中写入 U 或改用计算工况的真实 ODB。
- 云图、色标和文字保留；目前没有 GPU 后端。

完整包包含 Python 与几何依赖。原创代码采用 MIT，第三方组件保留各自许可证。实际验证与已知限制见 README 和 `v0.2.3/验证记录_v0.2.3.txt`。
