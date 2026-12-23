# 其他生成能力的流程和限制

模型、参数、输入槽位和取值以 `--help` 和 `who_am_i` 的实时说明为准。

## 主体（Element）

- 创建图片主体时，运行 `element_create --name <名称> --cover <主图> --secondary <辅助图>...`，辅助图 1 至 3 张。创建视频主体时只传 `--video`，图片和视频不能混传。两种主体都可以加可选的 `--voice <mp3>`。
- `--tag` 至少填一个。取值必须从 `kling tool_list` 中 `element_create` 的实时说明里选择，原样传入，不翻译，也不固定写成某个值。
- 绑定前先运行 `element_list` 找到主体 id，再运行 `element_get <id>` 查看完整的 `resource` 和主体类型。目标模型必须在 `who_am_i` 中声明支持 `elements`，并且工具说明没有禁止这种主体类型或调用方式。如果 `who_am_i` 的声明与工具说明冲突，或无法确认是否支持，把情况告诉用户并暂停，不要用收费任务试探。
- 绑定时，在提示词中用 `<<<id>>>` 占位，同时在命令里传 `--elements` JSON 数组。数组每项包含 `id` 和 `bindName`；模型说明要求时再加 `type`，值取自 `element_get`。不要只在提示词里写占位符而漏传 `--elements`，也不要对不兼容的模型传 `--elements`。
- 更新主体时只传要修改的字段，不要传 `--cover`。CLI 会先取回现有主体，再合并修改，图片主体的主图沿用原图。`--secondary` 一旦传入就是整组替换，替换后仍需保留 1 至 3 张辅助图。增删辅助图前，先列出当前图片，让用户确认最终保留哪几张。
- 删除主体前，复述准确的 id 和名称，取得用户明确同意后再运行 `element_delete`。

## 多图参考、首尾帧与视频修改

- 多图参考、首尾帧和关键帧的槽位名与数量上限以 `who_am_i` 为准，按槽位名用 `--input <槽位>=<路径或链接>` 传入。提示词按模型说明指代输入，例如 `图片1` 对应 `image_1`。引用主体时还要同时传 `--elements`，写法见「主体（Element）」一节。
- 4.5 Preview 的多图或角色参考使用参考图板，做法见 `references/video-recipes.md`。
- 用 `omni_ref_video` 传参考视频时，如果 `who_am_i` 的模型说明写明参考视频按秒计费、输入时长计入计费时长，提交前把这一点告诉用户。
- 用 `omni_ref_video --video` 修改已有视频时，传作品链接或本地文件，不传 `workRef`。480p 样片和超过 30 秒的视频不能直接修改。
- 用 `omni_ref_video --video` 修改已有视频并保留原声时，按模型说明设 `keepOriginalSound=true` 且 `enable_audio=false`，两者只能有一个为 `true`。

## 音频与音色

- 使用音频工具前，先用 `kling tool_list` 确认音频工具已对本账号开放，再用 `who_am_i` 确认有可用模型且输入槽位支持音色。`voice_create` 尤其如此：未开放时不要上传文件。
- 工具或模型不在列表中，或返回分批开放、白名单类拒绝时，按 `references/errors.md` 的未开放情况处理。
- 用 `voice_list` 查看个人音色和官方音色，取真实的音色 id。新建个人音色需要用户明确提出，并由用户提供清晰的单人样本。
- `text_to_audio` 的 `fast` 模式支持 0 至 3 个音色，输出混音文件；`pro` 模式支持 0 至 10 个音色，可分轨并继续编辑。传音色时，按顺序重复传 `--voice <id>`，提示词中按同样顺序用 `<<<audio_1>>>`、`<<<audio_2>>>` 等标记对应音色。
- 用 `audio_edit` 编辑前，先用原任务号查 `query_tasks`，确认最新作品的 `canEdit=true`，再把最新 `workRef` 传给 `--source_work`。源作品占 `audio_1`，新增音色从 `voice_2` 到 `voice_11` 连续绑定，提示词中用 `<<<voice_2>>>` 等标记。
- 在 `omni_ref_video` 中使用音色时，`--voice` 接在 `--audio` 之后，两者共用音频槽位上限。
- 下载音频或分轨时，用最新 `workRef` 通过 `query_tasks` 的下载参数按格式获取，可用格式以返回的 `audioDownload.formats` 为准。把下载链接和文件名交给用户。

## 动作控制

- 先查看 `who_am_i` 中 `motion_control` 的模型和参数。
- 主体图 `--image` 必填。动作来源二选一：用 `--video` 传入本地或公网的动作视频；或先运行 `motion_library_list` 取得 `motionId`，再用 `--motionId` 传入。`--video` 和 `--motionId` 不能同时传。
- 显式传入 `--model`、`--motionDirection` 等必填参数。非交互环境中缺少必填参数时，CLI 会一次列出全部缺项并退出，不上传也不提交；补齐参数后再运行。
