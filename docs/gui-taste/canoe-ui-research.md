# CANoe UI 交互界面深度调研与工程借鉴

日期：2026-12-26。目标：联网核查 Vector CANoe 的界面架构、交互机制与视觉语法，对照 `pyside6-taste` 现有规范，把可借鉴的工程品味落成**具体、可判定**的规则。

---

## 0. 结论速览

1. **CANoe 的品味核心不是"灰白直角"，而是"工程可验证性"**：数据源显式、处理链可见、时间基统一、多视图对齐、显示与留存解耦、过滤分层、模式与生命周期清晰。视觉克制只是这套验证逻辑的外在结果。
2. **本工程已吸收视觉层与通用交互层**：方案A（`tokens/industrial.json`）的三张 CANoe 历史截图、`RULES.md` 第 1–13 条已覆盖白底 1px 直角、12px/20px/24px 密度、红绿灰三态、可折叠、固定操作区、屏幕适配、状态可信、同屏比较。这些方向被 CANoe 19 的新版界面反过来印证。
3. **真正的缺口在交互契约**：配置态/运行态/分析态与生命周期锁、数据流与处理链可见、跨视图共享参考点与一键同步、显示过滤与数据流过滤分层、全局显示格式契约、从异常到证据的一跳路径、窗口标题栏即操作位与聚焦恢复。本轮据此新增 `RULES.md` 第 14–20 条、`TASTE.md` A5–A9、`DESIGN.md` 第 7 节，并补足 `industrial.json` 的对应 token 与 QSS 规则。
4. **明确不借鉴**：无文字的密集图标墙、隐藏后难恢复的菜单、个人观察配置与工程文件强耦合、状态只靠颜色表达、Win7 式立体渐变按钮。CANoe 的用户抱怨恰好集中在这里，是品味的边界而非目标。

---

## 1. 证据来源与实证方法

| ID | 来源 | 类型 | 关键证据 | 链接 |
|---|---|---|---|---|
| E1 | Vector《CANoe DE Family Product Information》 | 官方产品资料 | Measurement Setup 数据流图；Trace 过滤/渐隐未变化数据/事件着色/Marker/统计；拖拽配置分析窗口；状态栏直接启停 Logging；Window Synchronization；Graphics 测量与差分光标 | https://cdn.vector.com/cms/content/products/canoe/canoe/docs/Fact%20Sheets/CANoe_ProductInformation_EN.pdf |
| E2 | 《CANoe 开发从入门到精通》第 3 章（清华大学出版社，CANoe 11.0） | 系统教材 | Ribbon 页签与组（Measurement / Appearance / More）；Quick Access Toolbar；Home 的 Start/Stop/Step/Break/Animate、Online/Offline、Real Bus、dec/hex、sym/num、Window Synchronization；Step-length 在 Offline 下置灰；Desktop 布局切换 | https://www.tup.tsinghua.edu.cn/upload/books/yz/075252-01.pdf |
| E3 | Vector Quick Tip《不受屏幕尺寸和缩放比例的影响：面板桌面布局》（CANoe 19） | 官方 + 截图 | Dashboard 桌面布局自动适配屏幕尺寸、分辨率与缩放；后台视图集中设置/转换现有配置；双击标题栏临时放大并置前，单击平滑返回；右上角 `Search windows...` 与 Contents 侧栏 | https://www.vector.com/zh/business-unit/testing-validation-diagnostics/resources/canoe-quick-tip-be-independent-of-screen-sizes-scaling/ |
| E4 | Vector Quick Tip《以智能充电为例，实现分析窗口的同步》 | 官方 + 截图 | Window Synchronization 在 Home→More 激活；在某个窗口把鼠标移到参考点点击，Trace / Graphics / State Tracker 等所有窗口图形对齐到同一参考点 | https://www.vector.com/zh/business-unit/testing-validation-diagnostics/resources/canoe-quick-tip-synchronization-analysis-window-smart-charging |
| E5 | Vector Quick Tip《通过早期事件过滤提升性能》 | 官方 + 截图 | 高数据率下实时显示全部数据会导致界面缓慢或漏显；Measurement Setup 增加早期过滤分支，可在过滤后仍把全量事件写入 Logging 供离线分析 | https://www.vector.com/zh/business-unit/testing-validation-diagnostics/resources/canoe-quick-tip-boost-performance-through-early-filtering-of-events |
| E6 | Vector Quick Tip《借助 Protocol Monitor 更轻松地分析以太网网络》 | 官方 + 截图 | 验证概览按 Severity 分级（红叉/黄叹号/蓝 i）列名称、协议、时间、节点、描述；可一键创建 Trace 过滤器；窗口同步直接跳到对应时间戳 | https://www.vector.com/zh/business-unit/testing-validation-diagnostics/resources/canoe-quick-tip-ethernet-network-analysis-protocol-monitor/ |
| E7 | Vector Quick Tip《联合评估基于信号与基于报文的日志文件》 | 官方 | 共同时间基、时间偏移列、Synchronize Windows + Graphics 测量光标跳转到指定时间戳 | https://www.vector.com/en/business-unit/testing-validation-diagnostics/resources/canoe-quick-tip-evaluate-signal-and-frame-based-logging-data/ |
| E8 | Vector Support KB《Comparison of Trace Window Features》等 | 官方支持 | Trace 的缓冲与历史、Detail/Statistics/Difference 视图、预定义过滤器/列筛选、Measurement Setup 过滤器作用于缓冲而 Trace 内过滤器只作用于显示、两者均可在运行时修改、条件搜索、Marker Bar、第二输出区、Rx/Tx/Sim 方向列 | https://support.vector.com/sys_attachment.do?sys_id=3aada43b1b6a58548e9a535c2e4bcbed |
| E9 | Vector Support KB《How to Handle "Grayed Out" Big Amounts of Data in the Graphics Window》 | 官方支持 | 数据量超出缓冲上限时曲线以浅色/灰显表示压缩、未显示全部采样点，并给出 Buffer Limit 调整路径 | https://support.vector.com/kb?id=kb_article_view&sysparm_article=KB0011899 |
| E10 | Saab 学位论文等社区与工程记录 | 用户反馈 | 界面与功能布局复杂、新手学习成本高；菜单隐藏后难恢复；Graphics 信号配置难以按个人保存；工程重命名与关联资源路径耦合；参数配置错误导致无报文/错误帧 | https://www.diva-portal.org/smash/get/diva2:214938/FULLTEXT01.pdf （另有 51Testing `tid=1435445`、EDABoard `339801` 两条社区记录，2026-12-26 实测分别返回 HTTP 567 / 403，仅作历史线索，不作为结论依据） |
| E11 | 本仓库 `references/screenshots/` 三张 CANoe 历史截图 | 本地基准 | Trace 窗口（01-trace）、Measurement Setup + Simulation Setup（02-measurement-setup）、Network Hardware Configuration 对话框（03-hardware-dialog） | 本地文件 |

**实证补充**：从 E3/E4/E5/E6 官方页面下载了 CANoe 19 的界面截图，保存在 `scratch/research/`（`dash-0.png` / `dash-1.png` / `sync-1.png` / `early-0.png` / `proto-1.png` 等）用于逐项核对。这些是 Vector 版权图片，仅作本地实证，不打包进可分发的 skill 目录；规则文档只引用官方页面与图注。2026-12-26 复核链接：除上述两条社区记录外均可达；E1 的 PDF 对 HEAD 请求返回 403，用 GET 可正常获取。

---

## 2. CANoe 界面解剖

### 2.1 架构层：工作流驱动的 Ribbon + 可切换工作区

- **顶层页签按工程职责排列**：File / Home / Analysis / Simulation / Test / Diagnostics / Environment / Hardware / Tools / Layout（E2）。这不是按控件类型分组，而是按工程师的工作阶段划分：搭环境 → 配硬件 → 启停测量 → 看总线 → 做诊断/测试。
- **页签内部按"组"分段并常驻组名**：Home 分为 Measurement（Start/Stop/Step/Break/Animate/模式）、Appearance（dec/hex、sym/num）、More（Window Synchronization、Write、Panel、Favorites）；组名固定在功能区底部（E2、E4 截图 `sync-1.png`）。
- **两层常驻操作**：Quick Access Toolbar 放最小高频集（Start/Stop/Open/Save/Options）；状态栏放运行计时（`00:00:27`）、总线模式与 Logging 快捷开关（E1、E2、E3 截图 `dash-0.png`）。
- **工作区预设而非单页堆叠**：Configuration / Analysis / Trace / Tracking / Setup 等 Desktop 布局按任务切换窗口集合（E2、E11）。CANoe 19 的 Dashboard 布局进一步按屏幕尺寸、分辨率与系统缩放自动排布，并允许在后台视图集中设置和把已有配置一键转换（E3）。
- **功能过多的补救入口**：右上角 `Search windows...` 与 Contents 侧栏（E3 截图 `dash-0.png`），而不是把所有入口永久铺在界面上。

### 2.2 状态层：模式与生命周期是一等公民

- **全局模式显式可见**：Online / Offline、Real Bus / Simulated Bus 由 Home 的显式下拉切换，标题栏同步显示工程名、`[Real Bus]` / `[Simulated Bus]` 与未保存 `*`（E2、E11）。用户不需要点进设置才能知道当前在跟真总线还是仿真总线打交道。
- **配置态与运行态分离且锁可见**：Measurement Setup 的分析链需在 Start 前配置，运行后该配置界面被锁定（E2、中文工程实践）；而 Trace 窗口的预定义过滤器与列筛选在运行中仍可调整，且作用范围不同——Measurement Setup 过滤器改变进入缓冲的数据，Trace 内过滤器只改变可视化（E8）。"哪些能运行中改、哪些不能"由界面职责划分，不是含糊地全部禁用。
- **禁用状态随模式联动并可查**：Step-length 输入框仅在 Simulated Bus 可用，Offline 模式下置灰（E2）。
- **数据不完整要如实表达**：Graphics 窗口数据超过缓冲上限时曲线灰显，表示"当前压缩显示，未呈现全部采样点"，并给出 Buffer Limit 的调整路径（E9）。不把性能截断伪装成数据为空。

### 2.3 数据流层：图形化因果链

- **Measurement Setup 是数据流图**：`Sim./硬件 → Offline/Online 选择 → 通道/事件/变量过滤 → CAPL 程序节点 → 触发器 → 分析窗口（Trace/Graphics/Data/State Tracker/Statistics）与 Logging`（E1、E5 截图 `early-0.png`、E11）。
- **连接上的开关可就地启停**：蓝色小方块表示支路通断，双击断开/接通（中文实践与 E11 一致）。因果链不是只读示意图，而是可直接操作的配置面。
- **显示减负与全量留存解耦**：Early Filtering 在数据流早段剔除不需要实时显示的系统变量或通道事件，同时在下分支保留全量写入 Logging，供离线回放（E5）。这是"界面响应性"与"数据不丢失"同时成立的工程解法。
- **Simulation Setup 与 Measurement Setup 分工**：前者定义网络、节点、数据库与激励（系统是什么），后者定义数据源、处理与观察（数据怎么走）（E1、E11）。

### 2.4 观察层：共同时间基与跨视图同步

- **统一时间基 + 一键同步**：所有分析窗口基于同一时基；激活 Window Synchronization 后，在任一窗口（Trace / Graphics / State Tracker / Test Report）把鼠标移到参考点并点击，其他窗口图形对齐到该点（E1、E4、E7）。
- **Marker 锚定事件而非像素**：Marker 绑定到事件及其时间戳，可跨窗口显示；Marker Bar 以时间刻度加取值色块呈现状态序列（E1、E3 截图 `dash-1.png`、E8）。
- **可检查的动态细节**：Graphics 的测量光标/差分光标（仅暂停或停止时有效）、Fit All Signals、Y 轴独立或共享、信号高亮、统计列、CSV/MDF 导出（E1、中文实践）；Trace 的 Detail / Statistics / Difference 视图、条件搜索、第二输出区对比远距离时间戳（E8）。
- **双表示对照**：Data 窗口并列 Name / Value / Unit / Raw Value / Bar / Favorites，物理值与原始值同屏核对，条形给出量纲感，星标收藏关注项（E3 截图 `dash-0.png`）。
- **变化显著性**：Trace 对未变化数据渐隐或移除，重要事件着色，把注意力留给变化（E1）。

### 2.5 表达层：克制的视觉语法

| 维度 | CANoe 具体做法 | 证据 |
|---|---|---|
| 容器 | 白底 + 1px 灰边框 + 直角/极小圆角；细网格线；浅蓝选中态 | E3、E11 |
| 标题栏 | 浅蓝灰标题栏（老版渐变、新版 Dashboard 更平）；标题左侧名称，右侧折叠 `v`、弹出聚焦 `↗`、关闭 `×` 与窗口工具按钮；双击标题栏临时放大并置前，原文称「点击一下」平滑返回但未指明位置，方案A 具体化为再次双击或单击「恢复」按钮 | E3 截图 `dash-0.png` / `dash-1.png`、E11 |
| 强调色 | 蓝色只用于选中、开关、数据流与少量主操作；File 后台态用红色；无大面积色块 | E3、E4、E11 |
| 状态色 | 红叉=错误、黄叹号=警告、蓝 i=信息；错误行描述加粗 | E6 截图 `proto-1.png` |
| 数字 | 时间戳等宽字体、6 位小数（如 `154.780120`），列顺序稳定：Time / Chn / ID / Name / Event Type / Dir / DLC / Data / Data length | E1、E8、E11 |
| 显示格式 | 全局 `dec/hex` 与 `sym/num` 开关一次影响所有分析窗口 | E2、E4 截图 `sync-1.png` |
| 曲线 | 按信号固定配色（蓝/橙/橄榄绿），左侧信号栏与曲线同色；轴、单位、量程与图例可直接读，颜色只作辅助 | E3 截图 `dash-1.png` |
| 快捷入口 | 右下或底部状态栏显示计时与模式；窗口右上角搜索框 | E3、E11 |

### 2.6 效率层：从异常到证据再到动作的最短路径

Protocol Monitor 的验证概览是典型范式（E6）：按 Severity 分级列出违规名称、协议、时间、网络节点与描述 → 对某条违规**一键创建 Trace 过滤器**深入查看 → 用**窗口同步**直接跳到所有分析视图的对应时间戳。用户不需要手工抄下 ID 或时间，再逐个窗口粘贴筛选。

同类逻辑还有：从 Symbol Explorer 或 Trace 把信号拖到 Graphics / Data 即刻加入观测；分析窗口布局可拖放复制/移动（E1、E7）。

---

## 3. 与当前工程的对照矩阵

| 维度 | CANoe 做法 | 本工程现状 | 判定 | 落地 |
|---|---|---|---|---|
| 视觉基调 | 白底、1px 边框、直角、蓝色仅强调、20/24px 密度、12px 字号 | `industrial.json` 与 TASTE A1–A4 已固化 | **已借鉴** | 保持；本轮只补 token 与具体组件规格 |
| 状态与分级 | 红/绿/灰语义色 + 文字说明，警告/信息分级；状态来源与时效可查 | RULES 3/9 已覆盖三态 | **已借鉴** | 同步扩展 RULES 3 分级语义，补 warn/info 视觉契约 |
| 折叠与空间 | 面板可折叠、观察区优先、固定操作区、屏幕缩放适配 | RULES 1/4/5/6/7 已覆盖，且比传统 CANoe 更严格 | **已借鉴并超越** | 吸收"双击标题栏临时聚焦 + 一键恢复" |
| 工作区预设 | Desktop / Dashboard 布局按任务切换，后台集中设置，自动适配缩放 | RULES 1/6 提到恢复默认布局，但没有布局预设与集中管理契约 | **缺口** | 新增 RULES 20、DESIGN 7.6 |
| 模式与生命周期 | Online/Offline、Real/Simulated 显式；配置态锁定、运行态可调过滤器；禁用可解释 | RULES 8/9 有目标与状态语义，但没有"运行阶段/配置锁"规则 | **缺口** | 新增 RULES 14、DESIGN 7.1 |
| 数据流与处理链 | Measurement Setup 有向图 + 通断方块 + 旁路全量留存 | 无对应规则 | **缺口** | 新增 RULES 15、DESIGN 7.2 |
| 跨视图时间同步 | 共享时间基、Window Synchronization、Marker 绑定事件、Marker Bar | RULES 10 要求同屏比较与动态视图稳定，但没有"同步参考点"机制 | **缺口** | 新增 RULES 16、DESIGN 7.3 |
| 分层过滤与降噪 | 数据流过滤 vs 显示过滤；未变化值渐隐；早期过滤 + 全量 Logging | RULES 5/10/12 有筛选相邻与动态观察，但没有"过滤分层/留存不丢/变化降权" | **缺口** | 新增 RULES 17、DESIGN 7.4 |
| 全局显示契约 | dec/hex、sym/num 全局切换；物理值与原始值并列；等宽小数对齐 | RULES 13 有等宽、靠右、同列精度，但没有全局格式与双表示 | **部分借鉴** | 新增 RULES 18、DESIGN 7.5 |
| 异常一跳路径 | 违规分级 → 一键建过滤器 → 同步跳转时间戳 | RULES 9 要求阻塞给出下一步，但没有"证据→动作"直达规则 | **缺口** | 新增 RULES 19、DESIGN 7.7 |
| 标题栏即操作位 | 标题栏含折叠/聚焦/关闭与窗口工具；双击聚焦 | RULES 1 要求折叠恢复入口，但未规定标题栏承载与聚焦动作 | **部分借鉴** | 新增 RULES 20、TASTE A6、DESIGN 7.6 |
| 图标墙与纯图标按钮 | CANoe 大量纯图标工具按钮，新手难辨认 | 方案A 无图标体系；方案B 用 FluentIcon 且主按钮带文字 | **不借鉴** | TASTE A9、DESIGN 6 明确禁止纯图标承载关键动作 |
| 工程与资源耦合 | 工程名绑定 `.cfg` 文件名，重命名需手工改关联路径 | 与本工程无关 | **不借鉴** | 仅作为反例记入报告 |

---

## 4. 根因：这些机制为什么构成"品味"

1. **有限视口与高频判断**：一次判断要同时看报文、曲线、状态和当前选中项。CANoe 用工作区预设 + 双击标题栏临时聚焦解决"既要看全局又要看细节"，本工程则用可折叠 + 空间回收 + 固定操作区解决。二者合并后形成完整的空间治理。
2. **因果链决定信任**：用户必须能回答"数据从哪来、被谁改过、是否被截断、我改的是哪条支路"。显式数据源、可见数据流、通断开关和灰显压缩提示，都是让系统状态可验证，而不是让界面更漂亮。
3. **判断依赖跨视图证据对齐**：异常发生在某一时刻，但解释它往往要跨多个视图。共享时间基 + 锚定事件的 Marker + 一键同步，把"跨窗口按时间戳人工比对"压缩成一次点击，直接对应 `RULES.md` 第 10 条的同屏比较。
4. **数据洪流下注意力有限**：实时显示全部数据既拖慢界面又淹没变化。分层过滤、未变化值降权、显示与全量留存解耦，让"看得清"和"不丢数据"不再互斥。
5. **误操作代价高**：真实总线上的启停和写入不可随意试错。配置态与运行态分离、锁定可见、模式显式、禁用原因可查、动作按后果分级，是工程软件与消费级应用最根本的品味分界。

---

## 5. 不借鉴清单（品味的边界）

| 现象 | 证据 | 不借鉴的理由与对应约束 |
|---|---|---|
| 几十个纯图标工具按钮密集排列 | E2、E3 截图 `dash-0.png`、E10 | 方案A 没有图标体系；方案B 的关键动作也必须「图标 + 文字」。高频动作按任务归并，低频进入命名明确的「更多」菜单（TASTE A9、RULES 5） |
| 菜单/窗口隐藏后缺乏恢复入口 | E10 历史线索（社区菜单隐藏反馈，原链接访问受限）；RULES 1 既有原则 | 恢复入口始终可见、可键盘触达（RULES 1） |
| 个人观察配置与共享工程强耦合 | E10 历史线索（Graphics 信号配置保存反馈，原链接访问受限） | 用户布局、筛选与关注项作为用户偏好单独持久化，不污染工程配置（RULES 1/20） |
| 状态只靠颜色或缩写表达 | E8 的 `Dir`/`Sim` 列依赖领域知识 | 文字与语义色共同表达，技术标识作为补充而非唯一入口（RULES 3/9/12） |
| 立体渐变按钮与大量投影 | E11 老版 dock 标题渐变 | 方案A 仅保留 dock 标题渐变作为历史签名，其余禁止（DESIGN 2b/6） |
| 只增功能不减入口 | E10（学习成本高） | 新功能必须回答归入哪个任务组、哪个入口收起，禁止无差别新增常驻按钮（RULES 5/7） |

---

## 6. 本轮新增规则索引

| ID | 文件 | 一句话 | 触发条件 | 判定方式 |
|---|---|---|---|---|
| RULES 14 | `references/RULES.md` | 运行阶段、数据源与配置锁显式表达 | 界面有启动/停止/回放/联机与离线之分 | 模式与数据源在固定区可见；锁定项与运行中可调项区分；禁用给原因 |
| RULES 15 | `references/RULES.md` | 处理链与数据去向可追踪、可就地启停 | 存在采集→过滤/变换→显示/落盘的链路 | 每个节点标明来源、去向与通断；减负不得静默丢数据 |
| RULES 16 | `references/RULES.md` | 多视图共享参考点并可一键对齐 | 同屏多个视图观察同一对象或同一时间序列 | 标记锚定事件/时间戳；一处定位，相关视图同步；明确跟随/冻结 |
| RULES 17 | `references/RULES.md` | 过滤分层、重复降权、全量可回溯 | 输出持续追加、高频重复或量大到影响显示 | 显示过滤与数据流过滤分离；未变化项降权；过滤状态与命中数可见 |
| RULES 18 | `references/RULES.md` | 全局显示契约与双表示可核对 | 同一数值有多种进制、单位或符号表达 | 一处切换全局生效；原始值与工程值按需同屏；等宽与小数点对齐 |
| RULES 19 | `references/RULES.md` | 异常到证据与动作存在直达路径 | 列表/概览呈现告警、错误或验证失败 | 分级语义 + 一键筛选/定位/跳转；不要求手工抄标识跨窗口比对 |
| RULES 20 | `references/RULES.md` | 窗口 / 面板是独立操作单元，支持临时聚焦与布局预设 | 多区域/多窗口协同工作 | 自身边界承载折叠/聚焦/关闭；可临时聚焦并一键恢复且不覆盖偏好；布局预设与手动调整分离（具体手势见 TASTE A6 / DESIGN 7.6） |
| RULES 3（补强） | `references/RULES.md` | 三态与分级语义，系列色不与分级色混用 | 出现状态或严重程度分级时 | 文字与语义色共同表达；warn/info 扩展纳入 AA 对比度校验 |
| TASTE A5–A9 | `references/TASTE.md` | 方案A 工业风的具体形态品味 | 选定方案A 工业风 | 见各条 Decision 与 Evidence |
| DESIGN 7 | `references/DESIGN.md` | 可执行组件规格、 token 映射与看图清单 | 实现与验收方案A 界面 | 按 7.1–7.8 逐项核对 |
| industrial.json | `tokens/industrial.json` | 补齐状态分级、曲线系列、Marker 与状态栏 token | 生成方案A QSS | `render_qss.py --style industrial` + `audit.py --style industrial` |

---

## 7. 证据与限制

- 本轮结论来自 Vector 官方文档、Quick Tips、Support KB、公开教材与社区记录，以及本地下载核对的 CANoe 19 官方截图；**未在本机安装 CANoe 实机复现操作**。规则中凡涉及交互行为的部分均按"实现要求 + 验收方式"表述，不把官方截图推断为已实测行为。
- 现有 `RULES.md` 第 1–13 条定位于跨方案底层约束；本轮新增的 14–20 条同样保持**业务无关**，只在 `TASTE.md` A5–A9 与 `DESIGN.md` 第 7 节把 CANoe 的具体形态落到方案A，避免把 CANoe 的专有对象（CAN 报文、DBC、Trace 等）塞进通用硬规则。
- 本轮仅更新规范、token 与文档，不修改目标业务代码；交互与屏幕适配仍须在接入本技能的目标工程中按 `DESIGN.md` 第 5a 节执行验收。
- 管线验证：`render_qss.py --style industrial`（63 条 QSS 规则 / 57 token）与 `--style fluent`（48 / 50）均通过，两套 `audit.py` 均为 PASS（0 failures）。验证中复现并修复了 `audit.py` 的既有缺陷——按绝对 `path.parts` 判断跳过目录时，本仓库路径含 `pyside6-taste` 会使源码扫描整体跳过、产生假 PASS；改为相对路径判断并排除生成物后，硬编码色值负向测试可正确报 FAIL。
- 评审后修复：`audit.py` 新增分级色与系列色在白底 / 浅面板底上的 AA 4.5:1 校验，新增 token 对比度负向测试能通过；`flow-switch` 修正为「`checked=True` 蓝实心接通、未勾选灰底断开」，断开态不再复用 `disabled` 配色，按钮最小 24×24px；`RULES 20` 抽象为通用契约，双击/恢复手势等 CANoe 具体形态下沉至 `TASTE A6` / `DESIGN 7.6`。
- 验收限制：新增 15 条 QSS 规则仅通过静态审计与色值校验，本机无 PySide6，未做离屏截图与真实 Qt 渲染验收；交互与屏幕适配仍须在接入本技能的目标工程按 `DESIGN.md` 第 5a 节完成。
