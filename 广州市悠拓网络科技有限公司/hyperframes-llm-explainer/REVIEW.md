# REVIEW — 《揭秘大模型运行背后本质》(hyperframes-llm-explainer)

日期：2026-10-26 · 时长 58.9s / 1768 帧 @30fps · 1920×1080 · 9 个 composition · 含旁白与音效

---

## 0. 交付物

| 文件 | 说明 |
|---|---|
| `renders/hyperframes-llm-explainer_with-audio.mp4` | **最终成品**：58.9s，旁白（Kokoro v1.1-zh, zf_001）+ 21 个音效落点，-16 LUFS / TP -1.5 dBTP |
| `renders/hyperframes-llm-explainer_2026-10-26_15-26-12.mp4` | 无声版（同画面，备用） |
| `narration.json` / `tts_generate.py` | 旁白脚本与生成器（换音色/改词后可重新生成） |
| `retime.py` / `align_beats.py` | 旁白定时钟重排 + 画面锚点对齐脚本 |
| `mix_audio.py` | 混音与封装脚本（音效落点、响度、mux） |

---

## 1. 声音方案（本次新增）

- **旁白**：本地 Kokoro v1.1-zh 专用中文模型（int8, 114MB）+ misaki 中文 G2P + 魔搭补下的中文词表 config.json；音色 zf_001（用户从 6 个试音样本中选定）。9 段解说共 48.6s，写在一处 `narration.json`。
- **定时钟**：voice is the clock——每镜起点对齐其解说词锚点，镜长 = 旁白 + 0.3s 引导 + 0.65s 收尾；总长 54s → **58.9s**。锚点对齐：答案词=「回答」(3.55/3.85s)、假设板=「是理解/还是」(1.4/2.2s)、装置图=「吃进上文/猜出下一个词」(2.3/3.35s)、bar 重排=「排出概率」(2.6s)、北 bar 高亮=「分数高」(3.9s)。
- **音效**（全部来自 media-use 离线库，只落在可见动作上）：北/京逐词落位 key-press ×2；8 个场景切换 whoosh/whoosh-short 轮换（reveal→token 用 whoosh-cinematic，峰值压切点）；5 个词元 chip 落点 key-press ×5；5 个向量点落点 pop/click-soft 交替；dist 排序高潮 impact-bass-2（全片唯一一次 riser→impact，峰值 44.16s）；loop「再猜一次」click-soft。每个音效峰值对齐画面后 1 帧。
- **无音乐床**：沙箱内无音乐源（HeyGen 无账号、Openverse/HuggingFace 不可达、MusicGen 权重被墙）。加床方式：把 MP3 放到 `assets/bgm/`，在 `mix_audio.py` 里以约 -31 LUFS（旁白下 0.14 音量）铺一条即可，或直接说一声我来合。
- **验证**（`hyperframes audio --json`）：kind=voice（0.83 置信度）、-16.0 LUFS integrated、true peak -1.5 dBTP、0 削波；静音图谱与 9 段旁白时长精确吻合，音效起峰均在画面动作后 1 帧。

### 过程中修掉的两个混音 bug
1. 内联重采样器把 24k 旁白压成一半时长且 2 倍速（静音图谱暴露）→ 改 ffmpeg 正规解码到 48k。
2. mux  glob 把上一次的成品当成输入视频，读写同一文件失败 → 排除 `*with-audio*`。

---

## 2. check 全量校验结果（全绿）

| 阶段 | 结果 |
|---|---|
| Lint | 0 errors / 0 warnings |
| Runtime | 0 errors / 0 warnings |
| Layout | **0 issues across 9 samples** |
| Motion | 0 errors / 0 warnings |
| Contrast | **27 / 27 通过 WCAG AA** |
| Craft | 1 warning：`film_silent`（全片无音乐轨，预期内，见 §4） |

### 过程中修复的 craft 警告（已全部消除）

| 警告 | 场景 | 修复方式 |
|---|---|---|
| text_below_floor ×9 | 全部 9 场景 | 场景时长重排（如 token sentence 1.2→1.9s、reveal hero 2.6→3.6s） |
| line_unread ×2 | token / reveal | 同上时长调整，保证可读时长高于下限 |
| dead_stretch | dist | 排序/着色 tween 2.0→2.6s、note 3.6→4.5s 并同步 DOM data-* |
| text_occluded | tension | `.hyp` class 错配修复后消失 |
| panel_out_of_canvas ×2 | embed | 页面坐标误挂 plane 子层 → 换算为平面相对坐标 |
| content_overlap ×2 | loop | 补 `#bei-chip{left:1190px}`/`#jing-chip{left:1410px}` + `data-layout-allow-overlap` |

---

## 2. QA 帧逐帧视觉审查（新版 9/9 通过，qa2 快照）

| # | 帧 | 审查点 | 结论 |
|---|---|---|---|
| ① | f130 | 「北京」可读、落在解说「直接回答」 | ✅ 3.55/3.85s 逐词入场 |
| ③ | f290 | 双假设划掉 | ✅ 划线像素级确认（y=516-519 满宽 4px 墨线） |
| ④ | f500 | hero 行完整 | ✅ 完成后 hold ≥ 2.85s（check line_unread 已消） |
| ⑤ | f670 | 五 chip 等距 | ✅ 词元 1-5 落轨 |
| ⑥ | f845 | 虚线圈 | ✅ 首都/中国两点被朱红虚线圈出 |
| ⑦ | f1040 | 最粗曲线连首都 | ✅ 「是」行高亮 + 三列曲线 |
| ⑧ | f1330 | 北 bar 朱红带名 | ✅ 排序后升至第一位 |
| ⑨ | f1565 | 北京合龙 | ✅ chip 入轨 + 回路箭头 + 答案合龙 |
| ⑩ | f1716 | 末行朱红只落在高亮词 | ✅ 「猜下一个词」朱红，其余墨色 |

（旧版 10 帧 + 8 接缝带审查结论依然成立：hook 淡出完成于切点、attention→dist 基线接力 y=859、loop 模糊退场与 claim 落点无缝；手机宽度可读；字体 2 loaded 无豆腐块。）

附加审查：
- **手机宽度（390px）**：hero / 末行关键文字仍可读（review-phone 两张表通过）
- **字体**：msyh / msyhbd 2 个 @font-face 均 loaded，无豆腐块
- **8 条转场接缝带**逐段审查干净：hook 淡出在切点前完成；attention→dist 基线接力（y=859）无跳动；loop 模糊退场与 claim 落点无缝

---

## 3. 核心根因（本片最大的渲染 bug，已修复）

9 个场景全部存在**"CSS 写了类选择器、元素没带这个 class"**的错配：
runtime 的作用域化管线本身正常（已用 postcss round-trip + preview 组装文件排除），
问题在 DOM 侧——如 CSS `.station{...}` 对应元素实际为 `class="clip"`。
共约 60 处补齐 class，附带修复 3 处 CSS 缺陷（`.arrow`/`#band` 漏 `position:absolute`、
`.strike` top 用错坐标系）与 hook 推镜结构。

---

## 4. 已知可接受项（非缺陷）

1. **film_silent 警告仍在 check 里**：该警告检查的是 HTML 无 `<audio>` 元素；本片音频为后置混音封装（成品 MP4 已验证有声），属预期。
2. **hook 推镜**为刻意设计：`transform-origin: center 75%` + plate 随内容整体缩放 1.4×，
   制造「贴脸看白板」的临场感；lint 的 `gsap_animates_clip_element` 只禁
   visibility/display/autoAlpha，scale 作用于 clip 元素是合法的。
3. **loop 北 chip 飞入时短暂压过 s2/s3**：运动设计使然（chips 从两侧滑入空位），
   已标注 `data-layout-allow-overlap`，1 帧内完成穿越，不遮挡文字。
4. **TTS 为本地神经声**：Kokoro v1.1-zh 是 82M 小模型，自然度不及云端大 TTS；换音色只需
   `python tts_generate.py --voice zf_002` + 重跑 retime/align/mix（模型与管线已缓存，约 10 分钟）。

---

## 5. 未构建内容（交付说明）

- **STORYLINES.md 中的 B / C 故事线未构建**：本片只落地了 A 故事线
  （《LLM 本质：查表→分词→压缩→注意力→排序→循环》）。
  B（多模态/上下文窗口）、C（训练与推理之分）留作后续扩展，叙事骨架已在文档中。
