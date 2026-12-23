---
name: simple-kling-cli
description: >-
  用 Kling CLI（kling / 可灵）生成和编辑图片、视频、音频：查实时模型规格和灵感值、提交付费任务、等待结果、下载、检查并修补成片。
  用户提到 Kling、可灵、kling-cli、灵感值，或要图生视频、文生视频、首尾帧、参考图生视频、样片转正片、查可灵任务时使用。
---

# 用 Kling CLI 生成图片和视频

所有可灵操作都通过 `kling` 命令完成。不直接请求可灵接口，不读取 `~/.kling/.credentials`，也不通过阅读 CLI 源码或日志来拼装请求。

## 流程

1. 查余额和可用模型。运行 `kling account -q` 看会员类型和剩余灵感值。命令选项看 `kling <command> --help`；模型、参数、可选值和输入槽位看 `kling who_am_i -q`，输出很长时按 `references/commands.md` 保存到临时文件再用 jq 读取。模型名和参数取值只以 `who_am_i` 为准。
2. 提交前征得同意。告诉用户要用的模型、分辨率、时长、画幅、参考素材和会员限制。用户同意后再提交，一次同意只提交一次。
3. 提交一次任务。命令加 `-q`，不加 `--poll`。提示词写成一行，用空格代替换行。记下返回的 `generationId` 和 `creditsConsumed`，立即告诉用户。
4. 等任务结束。状态为 `QUEUING` 或 `RUNNING` 时不要重复提交，也不要估计进度。如果当前环境支持后台任务，那就将其放做一个后台任务，不要轮询等待。不支持后台时每 20 至 30 秒运行一次 `kling query_tasks <generationId> -q`。排队超过 15 分钟按 `references/errors.md` 处理。
5. 下载并检查结果。状态变为 `COMPLETED` 后，用 `--output` 把视频保存到本地。用 ffprobe 和抽帧查看实际文件；片头带有参考图板时按 `references/video-recipes.md` 裁掉。最后向用户说明本地文件路径、实际时长和分辨率、画面内容、存在的问题和剩余灵感值。

## 规则

- 任务创建后，失败、超时、被拦截或结果不满意时，把原始报错和可选做法（继续等待、修改后重试、放弃）告诉用户，由用户决定，不要自动重提或改提示词。
- 权限不足或功能未开放时不要自行更换模型或参数，按 `references/errors.md` 给用户选项。
- `kling login` 是唯一的登录方式，登录失败时停下并把错误告诉用户。

## 更多资料

- `references/commands.md`：`--help` 查不到的信息：长输出的 jq 查法、返回字段、保存文件的行为。命令拼不熟或输出太长时读。
- `references/video-recipes.md`：角色参考图板、提示词写法、参考图板片头裁剪、成片检查和样片转正片。做视频前读。
- `references/capabilities.md`：主体、多图参考与视频修改、音频与音色、动作控制的流程和限制。用到这些命令时读。
- `references/errors.md`：报错原因和处理方法。命令报错、缺少模型或任务卡住时读。
