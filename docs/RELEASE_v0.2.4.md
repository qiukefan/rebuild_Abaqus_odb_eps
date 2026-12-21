# Surface Mesh Rebuild v0.2.4

## v0.2.4 异常折线自动校正

在“选择 ODB 并重建”模式下自动运行，无需填写节点号或打开额外开关。程序从当前帧的单元连接关系和相机投影识别共同节点，支持正向和反向绘制的折线。

- 仅处理单个开放子路径中恰有一段超差的情况。相邻短段须从真实投影节点附近出发，两条网格半边须共用一个节点。短段长度和端点校正距离均不得超过 0.06 pt。
- 校正后的线段必须唯一匹配原网格半边，残差仍须在 0.003 pt 以内。普通线段不放宽容差。图例、文字和受保护的路径不参与校正。
- 结果 EPS 旁的 JSON 报告中，`validation.cornerRepairs` 为空数组表示未触发校正。有记录时，`blackStrokeIndex` 和 `segmentIndex` 标识路径与线段，`nodeLabel` 为实际节点号，`shiftPt` 为端点移动距离，`originalResidualPt` 和 `correctedResidualPt` 为校正前后的残差，单位均为 pt。
- 免 ODB 模板模式缺少当前帧的三维节点证据，不执行此校正。升级后请用对应 ODB 重新生成 v0.2.4 模板。若仍有未通过校验的网格路径，程序停止输出，请核对原始 EPS、对应帧和相机。

完整 Windows x64 包为 `SurfaceMeshRebuild-v0.2.4-windows-x64.zip`。解压后保持 JSX 与同版本目录并列。
