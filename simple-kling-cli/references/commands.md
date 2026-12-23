# `--help` 查不到的信息

## 输出可能很长的命令

先把输出保存到临时文件，再用 jq 只读需要的字段，不要把整个文件打印出来。

| 命令 | 内容 |
| --- | --- |
| `kling who_am_i -q` | 全部工具的模型、参数、输入槽位和限制说明，JSON |
| `kling tool_list -q` | 当前账号可用的服务端工具、说明和输入结构，JSON |
| `kling <生成命令> --help` | 该工具全部模型的实时参数说明，纯文本，可能有几百行 |
| `kling query_tasks <generationId> -q` | 任务状态和很长的媒体链接，JSON |

下面的 `who.json`、`tools.json` 和 `task.json` 分别是保存在临时目录里的输出文件。

```bash
kling who_am_i -q > who.json

# 每个工具的默认模型和可用模型
jq -r '.body.availableModels | to_entries[] | "\(.key) (\(.value.defaultModel)): [\(.value.models | map(.model) | join(", "))]"' who.json

# 某个工具下各模型的参数和输入槽位（* 必填，[] 可选值，= 默认值）
jq -r '.body.availableModels.image_to_video.models[] | .model as $m | [$m, ([.arguments[] | .name + (if .required then "*" else "" end) + (if .allowedValues then "[" + (.allowedValues | join("|")) + "]" else "" end) + (if .default != null then "=" + (.default | tostring) else "" end)] | join(", ")), ([.inputs[] | .name + (if .required then "*" else "" end)] | join(", "))] | @tsv' who.json

# 某个模型的说明、参数和输入
jq '.body.availableModels.image_to_video.models[] | select(.model == "kling-video-v4_5_preview") | {model, description, arguments, inputs}' who.json
```

```bash
kling tool_list -q > tools.json

# 工具名和说明的第一行
jq -r '.body.tools[] | "\(.name): \(.description | split("\n")[0])"' tools.json

# 某个工具的完整说明和输入结构
jq '.body.tools[] | select(.name == "image_to_video")' tools.json
```

`kling <生成命令> --help` 的输出先保存到临时文件，再按模型名用文本搜索工具（例如 `grep`）查找。

```bash
kling query_tasks <generationId> -q > task.json
jq '{status: .body.status, works: [.body.works[] | {status, url, workRef, canUpscaleFinal, sampleInfo}]}' task.json
```

## 返回字段

- `kling account -q`：`body.membershipType` 是会员类型，`body.availableRemainCredits` 是剩余灵感值。
- 提交任务：`body.generationId` 是任务编号，`body.status` 是任务状态，`body.creditsConsumed` 是本次消耗的灵感值。
- 查询任务：`body.status` 的值为 `QUEUING`、`RUNNING`、`COMPLETED`、`FAILED` 或 `CANCELLED`，比较时不区分大小写。`body.works[0]` 包含 `url`、`coverUrl`、`workRef`、`canUpscaleFinal` 和 `sampleInfo.expireTip`。`url` 等媒体链接约 24 小时后失效。
- `-q`：只输出 JSON。不加 `-q` 时，JSON 前面会多出以 `[kling]` 开头的日志行，例如上传地址、提交的参数和保存路径。

## 保存文件

`--output <路径或目录>` 会等任务结束后下载文件，保存为 `<generationId>-1.mp4`，并打印 `[kling] 已保存：<路径>`。该选项不能与 `--poll 0` 同时使用。
