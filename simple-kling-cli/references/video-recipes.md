# 用角色参考图生成 4.5 Preview 视频

`kling-video-v4_5_preview` 的 `image_to_video` 没有单独的角色参考槽位，放进 `first_image` 的图片就是视频的第一帧。要用角色设定图保持人物一致，先把设定图做成与成片画幅相同的参考图板作为 `first_image`，再从成片里裁掉开头的图板画面。

## 1. 做参考图板

用下面的命令把设定图缩放到 1440 像素宽，再居中放到 1440x2560 的黑色画布上：

```bash
ffmpeg -y -i sheet.png -vf "scale=1440:-2,pad=1440:2560:(ow-iw)/2:(oh-ih)/2:black" -frames:v 1 ref_board_9x16.png
```

图板要求：不透明的 RGB PNG 或 JPG，短边不小于 300 像素，宽高比在 0.4 至 2.5 之间，文件小于 30 MB。其他画幅按同样的方法修改画布宽高。

## 2. 写提示词

提示词第一段原样写下面前缀：

```text
REFERENCE SHEET. The first frame is not part of the film: it is a reference sheet. The sheet is silent and is not shown: the film begins on the very next frame with a hard cut to shot 1, full frame, and never shows the sheet or its panels again. The panels are design reference only. All timings count from the cut.
```

接着写 `Panel Map：`，说明图板每个区域的位置和用途，例如「上排从左到右是正面、侧面、背面全身设定，下排是脸部特写和服装细节；全片只有这一个角色」。

然后按下面的顺序写画面和声音：

- 画幅与画风：宽高比、线条、上色和动画风格，例如「竖屏 9:16 手绘二次元动画，高饱和超流行图形风格」。
- 角色特征：写明必须与设定图一致的特征，例如眼睛、发型、鳍耳、尾巴、服装和徽章。
- 镜头：全片使用同一种镜头语言，例如「全程超广角鱼眼，透过圆形玻璃镜头看，圆形外是黑色暗角，靠近镜头的东西会被放大」。
- 分拍动作：按时间顺序每拍写一段，例如 `【0.0–0.5 秒｜背景色】动作…`，大约每秒一拍，写明手势、表情和镜头运动。仿照现成片段时，每 0.25 至 0.5 秒抽一帧，按画面实际内容写，不照抄原帖文字。
- 声音：曲风、BPM、乐器，以及哪个动作对应哪个鼓点或音效，并写明「无对白、无歌词、无旁白」。
- 画面干净：写明「全程无字幕、无文字、无水印」。

提示词上限为 16,000 tokens，常规几百个汉字即可。提交前把整段提示词合并成一行。

## 3. 提交任务

用 `image_to_video` 提交，`--model` 填 `kling-video-v4_5_preview`，`--image` 指向参考图板：

```bash
kling image_to_video --model kling-video-v4_5_preview --image ./ref_board_9x16.png --prompt "<合并成一行的提示词>" --duration 3 --resolution 480p --aspect_ratio 9:16 -q
```

提交前用 `who_am_i` 核对参数并征得用户同意；被拒绝时按 `references/errors.md` 处理，返回后按 `SKILL.md` 的流程等待和下载。

## 4. 裁掉开头的参考图板画面

模型常把参考图板当成第一个镜头，开头可能先播放一段向图板推近的画面，之后才切到正片。不同任务停留的帧数不同，可能从几帧到半秒左右。

下载原片后逐帧查看，找到第一帧干净正片的序号 `X`，用下面的命令裁掉前面的帧：

```bash
ffmpeg -y -i raw.mp4 -vf "select='gte(n,X)',setpts=PTS-STARTPTS" -af "atrim=start=X/FPS,asetpts=PTS-STARTPTS" -c:v libx264 -crf 18 -preset fast -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart clean.mp4
```

把命令中的 `X` 换成帧序号，`FPS` 换成实际帧率。`X=12`、`FPS=24` 时，音频起点为 `0.5` 秒。成片时长会比原片少 `X/FPS` 秒；需要准确时长时，提交时多申请相应秒数，并把 `raw.mp4` 和 `clean.mp4` 一起保留。

如果不想出现图板片头，可以先用 `text_to_image` 或 `image_to_image` 以设定图为参考生成一张真实开场关键帧，再把关键帧作为 `first_image`。这样会多花图片的灵感值，也可能与设定图有偏差，选择前先告诉用户。

## 5. 检查成片

运行下面的命令：

```bash
ffprobe -v error -show_entries format=duration,size:stream=codec_name,codec_type,width,height,r_frame_rate,nb_frames -of default=nw=1 out.mp4
ffmpeg -y -i out.mp4 -vf "fps=5,scale=180:-1,tile=8x2" -frames:v 1 overview.jpg
ffmpeg -y -i out.mp4 -vf "select='lt(n,16)',scale=180:-1,tile=8x2" -frames:v 1 first16.jpg
ffmpeg -hide_banner -i out.mp4 -af volumedetect -vn -f null -
```

逐项核对：

- 查看 `overview.jpg` 和 `first16.jpg`，确认动作是否出现、第一帧是否为干净正片、最后一拍是否停住。
- 记录实际分辨率、帧率、时长和音轨信息。
- 音量和波形只能说明有声音，不能说明声音内容。没有试听时，告诉用户音色和卡点未核实。
- 消费端默认输出左上角有「AI生成」、右下角有「Kling 4.5 Preview」标记，向用户说明。

## 6. 把样片转成正片

样片完成后返回 `workRef`、`canUpscaleFinal` 和 `sampleInfo.expireTip`，样片一般在 14 天内可以转正片。运行 `kling draft_to_final_video --model kling-video-v4_5_preview --source_work <workRef>`，服务端会沿用原提示词和素材。转正片需要会员权益，提交前按 `who_am_i` 和会员类型核对并经用户同意。
