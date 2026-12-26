# GUI taste 规则记录

2026-12-25 | 用户补充“这个品味到时候我会应用到别的项目中去” | TASTE 16、DESIGN 4/5、SKILL、README

将截图中的主次关系、对齐、间距和字体层级提炼为跨项目判断。Claude 建议的示例作为数据阅读场景的验证材料，原图尺寸留在本次观察记录中。原图约 1912 × 1080 像素，筛选控件与表头相距约 6 像素，主区与详情宽约 1193 和 532 像素，表格行距约 28 像素。标题与正文的实际字号无法从截图确定。

2026-12-25 | 用户认可截图的排布、字体和页面布局，偏好浅色 | RULES 5/13、TASTE 16/A2、DESIGN 2b/4/5/5a、SKILL、README、scripts/layout_demo.py

从截图提炼局部操作就近、同屏核对、按列比较和字重层级。Claude 评审建议补充可运行示例、截图验证和原图度量。示例使用模拟测点，原图比例仅供对照。两套主题在 1100 × 720 逻辑尺寸下实测行高为工业风 24、Fluent 28。已核对筛选、选行、无匹配、详情和趋势收起恢复及宽窄窗口切换。

2026-12-08 | 用户要求适配常用屏幕、滚动时操作固定、每个区域可折叠、按任务紧凑分配空间，并评审 BSTest 三张截图 | skills/pyside6-taste/references/RULES.md、DESIGN.md、TASTE.md、SKILL.md；review-2026-12-08.md | RULES 1/4/5/6；DESIGN 5a

范围已确认：直接更新通用规则并输出评审，本轮不修改 BSTest 代码。wayfinder 的目标澄清已完成，范围可在一轮处理，无需建立长期决策地图。评审含 30 条问题，区分可见证据、用户报告和待验证事项。

本轮为文档更新，没有目标 GUI 运行环境与业务源码参与验收；未宣称通过屏幕、滚动或交互检查。新增分辨率与缩放数值为测试场景，不是 QSS/控件几何 token，未调整两套样式 token。

2026-12-08 | 用户要求“提取其中底层的，通用的规则添加，具体的不要加” | skills/pyside6-taste/references/RULES.md、TASTE.md、DESIGN.md、SKILL.md；README.md | 补强 RULES 1/5/6；新增 RULES 7/8；TASTE 9/10；DESIGN 4/5/5a

从本轮十条批判提炼：主任务连续可达、观察空间优先、辅助信息渐进披露、空辅助区释放空间、收起后可确认生效设置、动作与作用目标明确、响应式保留用户布局。规则只保留通用约束，不记录具体业务对象、页面名称、源码位置或示例像素值；沿用现有屏幕与缩放验收矩阵。

本轮仅更新当前项目规范与验收项，不改目标业务代码或样式 token；未运行目标 GUI，交互与缩放验收仍待在使用本技能的目标工程执行。

2026-12-08 | 用户要求“使用第一性原理分析，一定要仅提取其中底层的品味，仅添加通用的规则” | skills/pyside6-taste/references/RULES.md、TASTE.md、DESIGN.md、SKILL.md；README.md | 补强 RULES 6/7/8；新增 RULES 9/10；TASTE 11/12；DESIGN 4/5a

从有限视口、注意力、短时记忆和可靠操作所需的事实依据出发，提炼同屏比较、关键结果优先、状态来源与时效、意图与事实分离、观察与操作范围分离、按后果区分动作，以及动态证据可检查。已覆盖的滚动、折叠与渐进披露沿用原规则；不固化设备类型、通道数量、页面布局、业务参数或图表按钮清单。

本轮仅更新当前项目的通用规范与验收场景，未修改全局技能副本、业务代码或 token；未独立读取目标工程或运行目标 GUI，不宣称完成目标界面的验证。

2026-12-08 | 用户要求从配置页批判中“使用第一性原理分析，一定要仅提取其中底层的品味，仅添加通用的规则” | skills/pyside6-taste/references/RULES.md、TASTE.md、DESIGN.md、SKILL.md；README.md | 补强 RULES 8/9；新增 RULES 11/12；TASTE 13/14；DESIGN 4/5a

从目标推进、有限注意力与操作前预期出发，提炼任务关系决定信息结构、编辑与保存闭环、控件能力与输入约束直接可理解；补强批量范围、动作完成后的状态、结果语义与适用性。空间、折叠、状态集中等沿用已有规则；不固化页面骨架、业务步骤顺序、设备字段、按钮清单或对象数量。

本轮仅更新项目内通用规范和验收场景，保留此前未提交修改；未改全局技能、业务代码或 token，未独立检查或运行目标 GUI。

2026-12-15 | 用户要求“提炼下面内容，更新我的设计品味”，并提供日志空间与折叠布局的优化记录 | skills/pyside6-taste/references/RULES.md、TASTE.md、DESIGN.md；docs/gui-taste/state.md | 补强 RULES 5/6/7；TASTE 8；新增 TASTE 15；DESIGN 4/5/5a

本轮沿用已有折叠、观察区优先和布局记忆原则，补强三个通用判断：固定操作区也有空间预算，按频率归并操作并保留必要控制；默认实际内容视口就能支持连续阅读与判断，不能依赖用户先腾空间；显示状态与业务运行分离，收起后保持必要更新和可信摘要，新内容不擅自展开、抢焦点或重置布局。具体业务区域、按钮清单、分隔比例、像素值和原记录的测试数量不固化为规范。

仅更新当前仓库的品味规则、设计约束与验收项；未改全局安装副本、业务代码或样式 token。来源是用户提供的记录，未独立检查或运行目标 GUI，不沿用原记录中的测试通过结论；本轮仅执行文档差异与一致性检查，GUI 交互和屏幕适配待目标工程验证。

2026-12-26 | 用户要求「联网深度调研 CANoe 软件 UI 交互界面，看看当前工程如何借鉴 CANoe 的风格和品味；这些品位做成规则，更加的具体明确」 | docs/gui-taste/canoe-ui-research.md、RULES.md、TASTE.md、DESIGN.md、tokens/industrial.json、SKILL.md、README.md | RULES 14–20；TASTE A5–A9；DESIGN 1/2b/5/6/7；industrial.json（severity.info / series.1–3 / marker.bar / statusbar.bg / filter.active 与 15 条 QSS 规则）；scripts/audit.py

基于 Vector 官方产品资料、CANoe 19 Quick Tips（Dashboard 布局、窗口同步、早期过滤、Protocol Monitor）、Support KB、公开教材与社区反馈，下载并核对官方截图（本地副本存 scratch/research/，不打包进可分发的 skill 目录）。通用硬规则新增运行阶段与配置锁、处理链可见、多视图同步、分层过滤与降噪、全局显示契约、异常直达、窗口聚焦与工作区预设 7 条；方案A 专属条款把分组、标题栏、数据表与时间轴、系列色与分级语义色、密度边界落成具体规格。明确不借鉴纯图标工具墙、隐藏难恢复入口、个人配置与工程强耦合。本轮未安装 CANoe 实机复测，未改业务代码，交互与屏幕适配待接入本技能的目标工程按 DESIGN 5a 验收。验证时复现并修复了 `scripts/audit.py` 的既有缺陷：原实现按绝对 `path.parts` 判断跳过目录，本仓库路径含 `pyside6-taste` 导致源码扫描整体跳过、审计假 PASS；改为按相对路径判断并排除生成的 theme 文件与 scratch 后，工业风审计 PASS（0 failures），硬编码色值负向测试能正确报 FAIL。

2026-12-26 | 用户评审确认「要学的是一个通用的底层的东西」，要求修复评审列出的全部问题 | RULES 3/20、TASTE A5–A9、DESIGN 7.2/7.6/7.7、tokens/industrial.json、scripts/audit.py、SKILL.md、docs/gui-taste/canoe-ui-research.md、docs/gui-taste/state.md | 通用层抽象化、P0 语义与对比度修复、审计增强

按「通用契约留通用层、CANoe 具体形态下沉方案A」原则修复：`RULES 20` 抽象为窗口/面板自身边界承载操作、临时聚焦与一键恢复、布局预设与偏好分离，双击/恢复手势与工作区预设细节下沉到 `TASTE A6` / `DESIGN 7.6`，并消除「单击标题栏任意位置恢复」与窗口选中、拖动的冲突；`RULES 3` 同步扩展 warn/info 分级语义。修正 `flow-switch` 的 checked 语义反转（`checked=True` 蓝实心接通、未勾选灰底断开，断开态不再复用 `disabled` 配色，最小 24×24px）。调整 `status.warn` 与 `series.1–3` 色值，使其在白底与浅面板底上均达 AA 4.5:1；`audit.py` 按当前方案实际定义的 QSS role 增加分级色/系列色对比度校验，硬编码色值与系列色对比度两组负向测试均能正确报 FAIL。证据表统一 `www.vector.com` 并标注两条不可达社区链接；`TASTE.md` 补 E 编号出处；`SKILL.md` 审计命令补 `--theme`。两套 `render_qss.py` 与 `audit.py` 均 PASS；新增 15 条 QSS 仅通过静态审计，本机无 PySide6，未做离屏截图与真实 Qt 渲染验收，待接入本技能的目标工程按 DESIGN 5a 执行。
