# 观澜书斋 V1.0 · 个人科研版

[打开书斋](https://richardweichao.github.io/guanlan/) · [全库检索](https://richardweichao.github.io/guanlan/#library) · [三维科研地图](https://richardweichao.github.io/guanlan/#graph) · [往期晨报](https://richardweichao.github.io/guanlan/#study/archive)

这里是公开阅读版。首页、文献库、科研地图、科研工作台与个人中心共享浏览器中的阅读进度。地图中可按问题、方法、论文、引文和试验登记探索。首次展开详细网络时会下载研究索引，加载时间取决于网速。

## 资料范围

肺癌库快照以 2026 年 12 月 15 日为检索日期，涵盖 451,907 条题录。研究日期和引用方向分别标记。共用登记、方法、专题或文本相似仅是需要核查的线索，不表示两项研究存在因果关系或彼此验证。自动标记不能替代阅读原始研究。导读供学习使用。

题录与关联信息来自 [PubMed](https://pubmed.ncbi.nlm.nih.gov/)、[Europe PMC](https://europepmc.org/)、[ClinicalTrials.gov](https://clinicaltrials.gov/) 等公开来源。检索口径见[检索式](https://richardweichao.github.io/guanlan/map/strategy.txt)。请在源记录中核对更正、撤稿和更新，以原文为准。逐篇查阅可使用原始来源或按需请求摘要。详细资料见[阅读器来源和许可](https://richardweichao.github.io/guanlan/study/CREDITS.txt)、[解剖模型说明](https://richardweichao.github.io/guanlan/geometry/source.txt)及[组件许可](https://richardweichao.github.io/guanlan/LICENSES.txt)。

## 个人资料

阅读记录、收藏、笔记、课题和自行选入的 PDF 留在当前浏览器。自动备份也在浏览器内，清除站点数据或更换设备前，请在个人中心导出个人记录并另行保管 PDF 原件。在同一浏览器内，旧版公开站的阅读记录可随升级迁入。用户自行发起的外部检索、摘要和原始来源访问会连接相应服务，请勿输入可识别的患者资料。

## 构建与出刊

使用 Python 3.9 或更高版本，在空的 `_site` 目录下运行 `python3 -B publish.py`。程序校验资源包的 SHA-256 和日期文件，再生成静态页面。reader.zip 包含原版阅读器以及可随站分发的论文。interface 包含界面和阅读器补充文件。catalog 和 network 分别包含题录、研究关联与分片查询索引。构建结果没有个人数据库、整库摘要原文或账户凭据。

每日晨报按北京日期追加 YYYY-MM-DD.json。每期在北京时间 06:30 起展示，晚到的刊期在部署后展示。主分支提交后，GitHub Actions 自动校验并部署。请只提交经过核对、可分享的题录与导读，避免覆盖已发布的刊期。
