# 报错与处理

| 看到的现象 | 原因 | 处理方法 |
| --- | --- | --- |
| 报错含 `AUTH.MembershipNeed` 或 `This feature is not available for the current account tier.` | 模型、分辨率或功能仅限会员使用 | 不要重试或重新登录。给用户两个选择：到 CLI 所属区域的官网开通会员（国内站 `https://klingai.com/app/membership/membership-plan?r=26`，海外站 `https://kling.ai/app/membership/membership-plan?r=26`），或改用 `who_am_i` 中当前账号可用的模型和参数。用户选定后再提交。 |
| `kling tool_list` 中没有某个工具、`who_am_i` 中没有某个模型，或报错提到分批开放、白名单 | 功能尚未向当前账号开放 | 告诉用户当前账号暂不可用，然后停止操作。不要重新登录、重试、切换区域或提交反馈。 |
| 报错含 `TASK.PointNotEnough`，或提示灵感值不足 | 剩余灵感值不足以支付本次生成 | 运行 `kling account -q` 确认余额，并给用户同区域的会员或充值页面。充值后先用原 `generationId` 查询任务；确认没有创建任务、没有扣费，并且用户同意后再重新提交。 |
| 参数错误：模型不在列表中、未知参数、取值不在允许范围内、缺少必填输入 | 请求在生成前被拒绝，不扣灵感值 | 按 `kling who_am_i -q` 中对应模型和参数的说明改好命令，把命令给用户看，用户同意后提交一次。 |
| 报错 `Generation not found` | `generationId` 写错，或该任务不属于当前账号 | 核对提交时保存的任务编号。不要编造任务编号。 |
| 任务状态为 `FAILED` 或 `CANCELLED`，或出现超时、内容拦截、服务错误 | 任务已结束，或在后续环节失败 | 把原始报错告诉用户，让用户选择：继续等待、说明改动后重试、放弃。 |
| 任务 `QUEUING` 超过 15 分钟 | 免费队列繁忙时会出现，排队时间可能较长 | 保留同一个任务编号，告诉用户仍在排队。用户要继续等待时，继续查询同一个任务编号，不要重新提交。 |
| 提交失败，但报错很笼统，例如「服务暂时不可用」「非法参数」 | 无法确定任务或扣费是否已经产生 | 查看命令输出中打印的 `who_am_i` 参数说明，按 `who_am_i` 核对参数和素材数量。告诉用户结果不确定，不要直接重新提交。 |
| 登录或鉴权报错，例如 401、令牌刷新失败 | 登录状态缺失或已过期 | 重新运行 `kling login`。如果反复失败，检查安装的包是否与账号区域一致：国内站使用 `@klingai/cli-cn`（klingai.com），海外站使用 `@klingai/cli-global`（kling.ai）。把对应的卸载命令 `npm un -g <包名>` 和安装命令 `npm i -g <包名>@latest --registry=https://registry.npmjs.org` 给用户，用户同意后再执行。 |
| 结果异常、`works` 为空、任务卡住、扣费异常 | 可能是平台问题 | 建议用户用 `kling feedback` 反馈：给出隐藏敏感信息后的摘要、相关的 `generationId` 和反馈分类，得到用户明确同意后再提交。同时说明反馈不会重试任务、不会退款，也不能修复原任务。 |
