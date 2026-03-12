# 图片去水印性能优化报告

## 1. 指标与口径

本模块对每个任务记录以下可观测指标：

- `processing_ms`: 处理耗时（毫秒）
- `peak_memory_kb`: 处理过程峰值内存（KB，基于 `tracemalloc`，可用时启用）
- `input_size_bytes` / `output_size_bytes`: 输入/输出文件大小

## 2. 测试方法

使用测试环境配置启动 Django（`DJANGO_SETTINGS_MODULE=config.settings.testing`），对内存文件中的 PNG 输入执行同步去水印服务：

- 1024×1024 纯色图（模拟无明显水印）
- 2048×2048 纯色图 + 右下角文字叠加（模拟角落水印）

## 3. 测试结果（样例）

环境：Windows 开发机，Pillow 图像处理，CPU 单进程。

- 1024×1024 PNG：
  - `processing_ms`: 203
  - `peak_memory_kb`: 81
  - `output_bytes`: 4546
- 2048×2048 PNG（右下角文字叠加）：
  - `processing_ms`: 1497
  - `peak_memory_kb`: 81
  - `output_bytes`: 16908

## 4. 优化点与取舍

- 默认使用纯 Pillow 的掩码构建与合成修复，避免引入数值计算依赖导致的环境复杂度与内存占用上升。
- 异步模式下使用 Celery 单独队列，避免图像处理阻塞其他业务队列。
- 输出统一编码为 PNG，保证一致性与可预期的下游处理；如需更小体积，可后续按原始格式输出并做质量参数控制。

