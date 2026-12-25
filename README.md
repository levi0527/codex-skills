# Codex Skills

在另一台电脑上复用实验规划、评审、存储收尾、报告和论文投稿流程。下表按实际任务列出本仓库维护的 9 个技能。

| 想做什么 | 使用哪个技能 |
| --- | --- |
| 制订实验协议、跟踪训练、按预先约定的条件收尾 | [research-cycle](research-cycle/SKILL.md) |
| 挑战实验设计、复核对照是否公平、判断证据能支持什么 | [review-experiment](review-experiment/SKILL.md) |
| 把研究结论转成继续、停止或暂缓的决定 | [research-decision-closeout](research-decision-closeout/SKILL.md) |
| 核对磁盘增量、重复文件与保留用途，把 `storage_review` 写回原记录 | [experiment-storage](experiment-storage/SKILL.md) |
| 把原始证据整理成中文报告、论文精读或项目档案 | [research-report](research-report/SKILL.md) |
| 根据反例修正已有技能的判断规则 | [reflect-skills](reflect-skills/SKILL.md) |
| 把机器人项目写成 RA-L 投稿：主线、溯源、出图、匿名视频、数据仓库、互审 | [ral-1-0](ral-1-0/SKILL.md)（RAL 1.0） |
| 按港科大（广州）技术汇报模板制作可编辑 PPT | [tech-solution-ppt](tech-solution-ppt/SKILL.md) |
| 把指定站点部署到已授权的 Vercel 项目 | [deploy-with-vercel](deploy-with-vercel/SKILL.md) |

## 在新电脑安装

### 科研包快速安装

在已安装 Git 和 Python 3 的 Linux、macOS 或 WSL 终端中，进入一个尚无 `codex-skills` 子目录的位置，复制执行整段命令。它会安装七个科研技能，并跳过大型 PPT 模板。

```sh
git clone --filter=blob:none --sparse https://github.com/levi0527/codex-skills.git &&
cd codex-skills &&
git sparse-checkout set research-cycle review-experiment research-decision-closeout experiment-storage research-report reflect-skills ral-1-0 &&
python3 install.py research
```

看到 `Installed 7 skills in ...` 即表示安装成功，末尾是实际安装路径。默认路径为 `~/.codex/skills`。重新打开 Codex，在项目中新建会话，然后输入：

```text
用 $review-experiment 帮我检查当前项目实验方案的对照组、评测分母和停止条件。
```

### 完整版安装

同时需要 PPT 和 Vercel 时，在装有 Git LFS 的电脑上使用完整检出。

```sh
git lfs install --skip-repo
git clone https://github.com/levi0527/codex-skills.git
cd codex-skills
git lfs pull
python3 install.py all
```

Windows 可将 `python3` 换为 `py -3`。默认目标是用户目录的 `.codex/skills`，设置了 `CODEX_HOME` 时使用其下的 `skills`。已有同名目录时安装程序会列出冲突并退出。更新时先运行 `git pull --ff-only`，将新版安装到空目录（如 `python3 install.py research --dest ../skills-preview`），再与现有版本比较并合并本机定制。需要多机使用同一版本时，安装前用 `git checkout <commit>` 选定同一提交。

### 跨项目存储检查

在 Codex 中输入「用 `$experiment-storage` 盘点本轮产物」即可调用。需要每轮触发时，可在用户级 `AGENTS.md` 中加入下列约定。

> 每轮训练、评测、采集或批量分析结束时（含失败、中断与放弃），应用 experiment-storage，在原实验记录写入 storage_review。大数据实验启动前记录保存频率、容量预留、保留用途与复查条件。依赖未知的产物记为待查，清理遵循已有授权。普通单元测试做轻量检查。

## 运行条件与可选资源

- 科研六项共用相对链接，安装时放在同一父目录。通用流程可独立复用；项目专用 profile 与原始实验记录由各项目自行维护。
- 存储盘点脚本读取 Unix 文件系统分配块和 inode；分阶段执行器使用 POSIX 进程组及 Python 3.9+。Windows 可在 WSL 的 Linux 文件系统中运行。执行器附示例协议，实际训练需提供项目适配器和验收指标。
- PPT 模板通过 Git LFS 保存，生成与渲染还需要目标环境具备演示文稿工具。Vercel 部署需要目标电脑配置对应 CLI 或连接并登录。飞书交付同样使用目标环境中已安装、已授权的飞书工具。
- 仓库还保留早期同步的 Codex 工具技能和 `.system/` 快照。安装命令只复制所选维护包；内置技能和插件随目标环境安装。
