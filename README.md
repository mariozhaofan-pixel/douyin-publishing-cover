# 抖音发布包与封面

Codex skill：`douyin-publishing-cover`，当前版本 **2.1.0**。

基于已有剧本、角色资产或最终成片，完成发布角度、标题与封面组合、双比例封面和整包定稿。默认保留四轮共创；已有明确选择直接复用。适合剧情、情感、生活、萌宠、音乐、产品等内容。

## 功能

- 根据当前素材建立事实锁，避免把旧设定或未出现的情节写进文案。
- 调研当期样本，产出标题、简介、置顶评论、4–6 个 Tag 与独立封面标题。
- 生成独立构图的 3:4 竖版、4:3 横版封面，校验文件和比例。
- 用本地 Pillow 脚本生成手机缩略图，不调用 imagegen，不改动原图。
- 记录四轮真实共创意见及对应文件哈希，支持案例检索、反馈与发布后复盘。
- 生图前说明焦点、人物关系、文字、色彩与横竖版分工；系列作品逐版积累视觉档案、采用与否决记录，形成可复用的系列识别。

本技能交付发布素材，不执行抖音平台发布。账号案例、真实指标、共创数据库和作品素材保存在各自项目目录。

## 安装

1. 解压安装 ZIP，得到 `douyin-publishing-cover` 文件夹。
2. 将整个文件夹放到 Codex 的 `skills` 目录。默认 Windows 路径为 `%USERPROFILE%\.codex\skills`；如配置了 `CODEX_HOME`，使用该目录下的 `skills`。
3. 确认最终路径为 `skills/douyin-publishing-cover/SKILL.md`，不要多套一层同名目录。更新已有安装前可先备份原目录。
4. 本地脚本需要 Python 3.10 或以上及 Pillow。进入技能目录后执行：

```powershell
python -m pip install -r requirements.txt
```

在 Codex 新对话中使用 `$douyin-publishing-cover`。如尚未显示新技能，重新打开 Codex。封面生成需要所在环境提供 imagegen；实际视频取证按需使用环境中的媒体工具。

## 使用示例

```text
使用 $douyin-publishing-cover，根据这份成片和项目资料制作抖音发布包，保留四轮共创，输出横竖版封面和本地手机缩略图。
```

本地 CLI：

```powershell
python scripts/harness.py --help
python scripts/validate_cover_pair.py --help
python scripts/local_preview.py --help
```

完整流程见 [SKILL.md](SKILL.md)；案例与复盘说明见 [references/library-and-review.md](references/library-and-review.md)。本地脚本不联网、不代发作品；调研与生图由使用该技能的智能体调用相应工具完成。

## 系列积累

以系列视觉体系为长期目标，用每张封面的设计推导和真实定稿逐渐积累。档案记录长期明确规范、观察到的重复选择、候选规则和历史退役规则；没有样本或真实传播指标时也能开始，不将单次喜欢当成流量验证。

新作品读取该系列当前档案并保存本片使用的快照，定稿后追加作品记录。系列数据保存在用户项目中，升级或重装技能不会覆盖它。规则与模板见 [references/series-identity.md](references/series-identity.md)；现有四轮和默认生图次数不变。
