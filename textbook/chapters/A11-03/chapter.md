# 银行多账户与多区域基础平台

<!-- page -->

## 第二个 Region 有备份，银行服务能恢复吗？

> **企业故障场景**　主区域不可达。值班员在异地恢复出 PostgreSQL，但是风险控制台仍旧对历史余额发出操作。平台接管的焦点是能否确认“最新可接受的账务状态”，以及在独立的 Region 上有无身份、网络、密钥和容量做到这一点。

把资源分布变成可证伪的架构判断。组织策略应能框住跨账户的权限。备份角色应能在主工作负载账户失联时独立恢复。业务应能关闭旧写入方，逐步重新开放读写，并从验证输出证明账本或审核记录仍然完整。

**学完能判断**　用 OU 和账户规划约束治理半径，解释 Home/Governed 与 Primary/Secondary 的区别，按资源和 Region 核对能力，以恢复关键路径计算预计 RTO、以可恢复业务提交位置估算 RPO。根据适用的公开规则写出控制证据。

先修 [A00-01 Landing Zone](../A00-01/chapter.md)、[A06-01 CloudTrail/Config](../A06-01/chapter.md)、[A07-01 Backup/DR](../A07-01/chapter.md)。本讲所有银行工作负载均为假设性案例。

<!-- page -->

## 按责任边界组织账户

![图 22.1 管理面、共享基础设施与工作负载](figures/accounts.svg)

| 账户或 OU | 谁持有何种控制 |
|---|---|
| Management Account | Organizations、启用可信服务访问、关键治理变更。避免承载业务和日常管理员任务 |
| Security OU | Log Archive 接收审计记录，Security Tooling 负责 delegated administration、集中告警与调查 |
| Infrastructure OU | Network Account 持有 TGW、地址/路由控制；Shared Services 提供解析、交付与依赖目录 |
| Workloads OU | Production 与 Non-production 分开。LedgerCore 与 RiskCase 分开生产账号，允许按合约交换业务信息 |
| Backup Account | 独立备份账户放入专门受护的 Infrastructure/Backup 子 OU，由恢复团队持有验收职责，安全团队复核权限 |
| Sandbox / Suspended OU | Sandbox 有限额和数据限制；Suspended 阻止普通业务写入，保留审计、取证和法定留存所需路径 |

图 22.1 的 OU 表示政策继承，账户表示 IAM 和账单边界。先选故障隔离单元，再安排托管运维。集中团队越容易变更全局状态，越需要独立审批和审计。账务生产写入主体不能同时控制备份留存和审计日志。

<!-- page -->

## 区域职责与可用性是两份清单

![图 22.2 新西兰主区域与澳洲受控恢复区域](figures/regions.svg)

Home Region 放 Control Tower 控制面。Governed Regions 决定治理覆盖。Primary Region 指实际承载业务的主要区域，Secondary Region 指已批准的备用站点。参考方案采用 Sydney（`ap-southeast-2`）作为治理 home 候选，New Zealand（`ap-southeast-6`）作为经审查的 workload primary 候选。Sydney 对获准数据提供 DR。两者选用前都要审核具体控制、服务及 Region opt-in。

| 服务或功能 | NZ / Sydney 文档核对 | 仍需证明 |
|---|---|---|
| Control Tower | AWS endpoint 两区均列出。NZ 是 opt-in Region，治理和 home 资格须按服务说明区分 | Control catalog、控制和配套能力，账户启用与通信 |
| IAM Identity Center | NZ 与 Sydney 均列于相关 Region 支持文档。NZ 某些通知由 Sydney SES 投递 | 组织访问的 opt-in、数据属性流向、多 Region 能力适用条件 |
| AWS Backup | 两区均列为 API endpoint | 资源类型、跨区域/账户 copy/restore 及 Vault 功能 |
| Network Firewall / VPC | 文档提供区域 API 支持 | 具体 endpoint 模式、AZ/吞吐量及 regional quotas |
| AFT / Service Catalog | [Control Tower 限制](https://docs.aws.amazon.com/controltower/latest/userguide/limits.html)列出 NZ 不支持 AFT 部署和 Service Catalog | Sydney 作为 AFT home 候选，另核可用性、连接依赖和费用 |

组织级 IAM、Organizations 与区域性计算、网络和数据服务的访问方式不同。Region Deny 评审 global service 排除条目、各 OU 的有效边界和治理依赖。跨区 TGW peering 需单独规划路由和故障域。 [Control Tower 端点](https://docs.aws.amazon.com/general/latest/gr/controltower.html) · [Identity Center 数据位置](https://docs.aws.amazon.com/singlesignon/latest/userguide/regions.html) · [Backup 区域功能](https://docs.aws.amazon.com/aws-backup/latest/devguide/backup-feature-availability.html)

<!-- page -->

## 阻断动作的边界与保护资源的边界

SCP 以受成员账户组织策略约束的主体为观察点。RCP 以在适用成员账户中受支持的服务资源为观察点，可以约束对资源的外部访问。两者都给允许权限设置上限，实际授予仍由身份和资源策略完成。管理账户不受这些组织政策的常规成员账户约束。设计时核对支持的服务、service-linked roles 等例外，回归测试批准的紧急路径。

**配置评审片段**

```text
caller         = workload-prod role (member)
requested      = copy encrypted recovery point
destination    = approved backup account / approved region
allow requires = actual granting policies + org boundary
                + destination vault and key policy support
```

先画清是哪个 principal 在请求哪个 API，对哪个资源生效。然后在独立 policy fixture 做正负例。比如“生产账户的备份角色能够复制到指定 vault”和“应用部署角色不能删除已锁定的恢复点”是两条独立合同。光看到 SCP 存在无法证明目标 vault 权限正确。

Region Deny 依赖 requested Region 及服务例外，无法证明所有数据留在该区域。应以数据流审计 DNS、模型/外部服务调用、日志、备份复制、支持流程与身份属性。 [AWS Security Reference Architecture](https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture/organizations-security.html) · [Control Tower Region Deny](https://docs.aws.amazon.com/controltower/latest/userguide/region-deny.html)

<!-- page -->

## 集中日志、配置与告警分别留证

![图 22.3 交易日志与检测事件的职责](figures/audit.svg)

CloudTrail 记录 API 活动，需明确哪些是 management events，哪些 data events 另行配置。组织 trail 应设计投递加密、日志完整性验证和独立读取。AWS Config 在来源区域记录受支持的资源配置与规则评估；aggregator 聚合来源数据，不替代 recorder，也不代替控制执行。Security Hub 汇聚 findings，GuardDuty 由所属服务及 Region 的成员/委派关系管理，先查接入覆盖，再订跨区聚合与操作权限。

KMS 设计要求密钥管理员、加解密使用者和审计员清晰分离。对应工作负载、日志与备份用不同密钥和受控跨账户 key policy。密钥和别名是区域资源。复制到备份区域后，目标 KMS 可用性与恢复角色的 decrypt 权限要独立演练。

对同一次发布对账：变更工单 → IaC commit 和 plan digest → 会话主体和 CloudTrail 请求 → Config 实际状态 → findings 或校验结果 → 例外，到期时间和责任人。 [CloudTrail organization trail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/creating-trail-organization.html) · [Config aggregators](https://docs.aws.amazon.com/config/latest/developerguide/aggregate-data.html)

<!-- page -->

## 哪些约束来自法律，哪些来自组织？

| 类别 | 可引用的依据 | 工程落地的证据 |
|---|---|---|
| 法律 | 新西兰 Privacy Act 2020 中 IPP 12 针对个人信息的海外披露及相关条件。是否属于披露、是否只是代为储存/处理需事实判断 | 梳理收集、处理、海外接收方及合同保护。明确支持人员、日志与密钥的访问地 |
| 适用监管要求 | RBNZ BS11 针对适用的大型注册银行及相应注册条件的外包政策 | 记录关键服务依赖、供应商风险、持续运营方案、合同和验证。由业务的合规职能判定适用性 |
| 监管未来安排 / 指引 | Deposit Takers Act 标准及实施路线图，按版本区分 consultation、最终标准及生效时间 | 评估 operational resilience、outsourcing 的差距和时间表。草案不能写成现行义务 |
| 企业政策 | 比如“敏感账务数据只在 NZ 复制”或“Sydney 恢复需特批” | 数据分类、例外工单、Region guardrails 和实际监测 |
| 技术最佳实践 | AWS SRA、Well-Architected 与金融服务架构资料 | 用控制、监控、演练和操作记录验证架构，保留 residual risk |

数据驻留仅是决策的一部分。列出 identity provider、DNS、上游支付渠道、第三方清算和 AWS 控制面的依赖。审核出口路径、替代供应商、跨区调用与事后审计。参考设计不提供合规结论。 [Privacy Commissioner IPP 12](https://www.privacy.org.nz/privacy-principles/12/) · [RBNZ BS11](https://www.rbnz.govt.nz/regulation-and-supervision/oversight-of-banks/standards-and-requirements-for-banks/banks-outsourcing-policy) · [DTA 标准实施路线](https://www.rbnz.govt.nz/regulation-and-supervision/deposit-takers-act/dta-standards-implementation-roadmap)

<!-- page -->

## 备份副本跨越账户之后如何恢复？

![图 22.4 独立恢复账户和异地恢复路径](figures/backup.svg)

图 22.4 用两个不同的动作组织设计：将恢复点复制到目标 vault，以及从选定恢复点恢复到隔离环境。跨账户复制条件包括组织与 vault policy、服务资源类型和加密方式。跨区域复制、交叉账户单步可用性、恢复测试与逻辑隔离 vault 都按资源功能矩阵核对。AWS Backup 在新西兰对部分资源有特定例外，比如 FSx for ONTAP 的跨区和跨账户复制限制。不能用端点可访问替代复制的技规验证。

Vault Lock 约束保留期和删除行为，compliance mode 有冷静期与锁定后限制。先由数据 Owner 和风险团队决定锁定范围、合法留存、恢复权限与例外条件。复制成功后，恢复角色在目标 Region 还需要可用 key、网络和配额。独立恢复验收应读取恢复出的最小真实业务不变量（例如账务每笔借贷平衡）和最新可用的提交时间。 [跨账户备份](https://docs.aws.amazon.com/aws-backup/latest/devguide/create-cross-account-backup.html) · [Vault Lock](https://docs.aws.amazon.com/aws-backup/latest/devguide/vault-lock.html)

<!-- page -->

## 恢复策略改变的是接管准备度

![图 22.5 Regional failover 的依赖与验收门](figures/disaster.svg)

| 策略 | 平时保有 | 接管时主要工作 |
|---|---|---|
| Backup and Restore | 可验证恢复点与可重建定义 | 启动网络、密钥和运行面，恢复数据，再放流量 |
| Pilot Light | 异地维持核心数据/依赖 | 启动缺少的组件并放大容量 |
| Warm Standby | 独立 Region 小容量全栈 | 受控扩容，重定向流量 |
| Active-Active | 多区接受业务流量 | 路由、冲突解决、跨区一致性与更复杂的演练 |

RTO 是对恢复时长的目标，RPO 是对可接受数据丢失窗口的目标。先封住旧写入者，依据依赖图恢复所需服务、对账后放读，再放写。不能把 DNS 已切换当作应用恢复。Failback 同样需要确认写入权、跨区数据追平、放流和审计，重新计入回滚风险。 [AWS Well-Architected DR strategies](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html)

<!-- page -->

## LedgerCore 与 RiskCase 怎样放进架构

![图 22.6 账务与风险独立部署、受控集成](figures/workloads.svg)

LedgerCore 是教学账务应用，可用来讨论账本不可变、余额投影与清算依赖。RiskCase 是教学风险案件应用，可用来讨论告警接入、授权和工单审计。本参考方案把生产实例放在 Workloads/Production 下的不同账户。非生产用单独账户和脱敏数据。两者独立数据库和写入身份。需要共享事件时，经过单独审计的接口或消息边界交换必要字段，定义幂等键、交付行为及重放权限。

正常路径：员工经 Entra/Identity Center 访问账户，应用工作负载使用独立短期角色。网络经 Network Account 接入统一 DNS 和受检查的连接。每个账户在本地 KMS 策略边界内加密，审计走 Log Archive，备份可由 Backup Account 在批准范围接管。监控将业务读写、账务对账、队列积压与告警时效分别纳入。风险关键信息和账务业务数据的保留期与外部访问由相关 Owner 批准。

接管先恢复并核对 LedgerCore 的可写点，随后恢复依赖事件的 RiskCase 并重放已批准的输入。两个项目的代码、AWS 账户与发布状态均不受该假设设计影响。 [LedgerCore 项目](https://github.com/miku-wwl/ledgercore) · [RiskCase 项目](https://github.com/miku-wwl/riskcase)

<!-- page -->

## 本地实验：用关键路径算恢复时间

[A11-03 模型](lab.py) 把区域接管分成有依赖的工作。执行 `python -B -m unittest discover -s . -v`。目标 `accept-traffic` 需完成对账和风险恢复。初始事件声明 5 分钟后，网络/密钥准备 12 分钟与计算准备 10 分钟并行。数据库在网络/密钥准备后用 25 分钟，账务对账用 12 分钟，风险恢复在数据库与计算完成后用 8 分钟；最后入口验证 6 分钟。

**模型输出**　账务路径 `5 + 12 + 25 + 12 + 6 = 60 min`。风险并行路径提前完成。密钥网络慢 15 分钟时，关键路径为 75 分钟。事件时间 88、最新可信提交 83，数据窗口为 5 分钟。RTO/RPO 目标需由业务批准。该样例估算不等于实际 SLO 或备份 SLA。

同时对授权做四个方向的检查：实际授予、SCP/RCP 适用边界、显式拒绝、跨账户的资源授权。模型的 4 项测试覆盖缺授予、显式拒绝/资源边界、关键路径/RPO 和异常依赖。不读取真实业务系统。只读 AWS 返回 Auckland 未 opt-in，Sydney 属默认可用范围。AWS Organizations 未启用，不能据此估算任何企业组织的现场结果。

<!-- page -->

## English interview practice

1. **How would you separate account ownership in a bank?** Isolate workloads, logs, security and recovery. Separate who can change production from who can approve and restore retained evidence.
2. **How do SCPs and RCPs differ?** SCPs limit permissions of affected member principals. RCPs limit access to supported affected resources. The applicable granting policy is still required.
3. **What is your decision before replicating outside New Zealand?** Map actual data and third parties, confirm legal and policy applicability, get explicit approval, then prove the selected service and copy path can uphold the agreed controls.
4. **Can a successful backup copy prove the RTO?** Only a restore with the required identity, region, keys, network, quotas and workload acceptance can provide recovery-time evidence.
5. **How do you avoid two writers during regional failover?** Fence the old writer, establish a single authority, reconcile the recovered state, and release writes only after acceptance.
6. **Where do you look when Config aggregation is empty?** Check which source accounts and Regions are in scope, whether recorders are active, delivery permissions and service support.

<!-- page -->

## 练习：恢复一张表不等于完成灾备

**题 1**　对账需要 12 分钟，出现差错要另加 20 分钟。以本讲依赖关系估算接管时间并解释两个并行步骤。

**题 2**　SCP 恰好允许 S3 与 KMS 操作。跨账户写入 backup bucket 被拒绝，列出要查看的权限和信任边界。

**题 3**　供应商提出把日志同步到 Sydney，理由是“治理 home 在 Sydney”。治理 home 能否作为许可？谁应决定，拿什么证据？

**参考答案**

1. 账务对账仍在最长依赖链上，恢复目标路径为 80 分钟；计算准备和密钥/网络并行，RiskCase 与账务对账可并行，但放流要等二者。
2. 先固定真实 caller 及 operation，查看其身份策略/边界、bucket 或 vault policy、KMS policy/授权、适用 SCP/RCP 和显式拒绝，并区分备份服务复制和应用直接写入。
3. 治理 home 不提供数据处理许可。由数据 Owner、合规和安全审批，依据日志字段、接收方、法律与内部政策、控制、合同及恢复证据完成裁定。

<!-- page -->

## 官方资料与验证范围

| 机制 | 官方资料 |
|---|---|
| 组织及区域规划 | [AWS SRA multi-Region](https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture/multi-region-architecture.html) · [Control Tower opt-in](https://docs.aws.amazon.com/controltower/latest/userguide/opt-in-region-considerations.html) · [AWS Regional Services](https://aws.amazon.com/about-aws/global-infrastructure/regional-product-services/) |
| 治理与恢复 | [AWS Config aggregate data](https://docs.aws.amazon.com/config/latest/developerguide/aggregate-data.html) · [Backup features](https://docs.aws.amazon.com/aws-backup/latest/devguide/backup-feature-availability.html) · [Backup cross-Region copies](https://docs.aws.amazon.com/aws-backup/latest/devguide/cross-region-backup.html) |
| 新西兰法律与监管资料 | [Privacy Act 2020](https://www.legislation.govt.nz/act/public/2020/0031/latest/whole.html) · [BS11](https://www.rbnz.govt.nz/regulation-and-supervision/oversight-of-banks/standards-and-requirements-for-banks/banks-outsourcing-policy) · [DTA timeline](https://www.rbnz.govt.nz/regulation-and-supervision/deposit-takers-act/dta-timeline) |

核对日期 **2026-12-05（NZDT）**。`LIVE_AWS_READ_ONLY_VERIFIED` 限账户和区域状态。已实际运行 `LOCAL_REPRODUCTION_VERIFIED` 的策略与恢复模型。组织、日志、灾备、银行集成是 `ARCHITECTURE_DESIGN_ONLY`，真实多账户、生产数据迁移和灾备现场验证是 `NOT_TESTED`。
