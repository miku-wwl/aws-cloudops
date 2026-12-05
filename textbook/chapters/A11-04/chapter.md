# 平台自助交付与运营卓越

<!-- page -->

## 账户已创建，为什么交付工单仍不能关闭？

> **企业故障场景**　开发团队要求开一个只放脱敏数据的 AWS 环境。账户已创建，申请被重复提交，第二次执行网络绑定时失败。交付界面显示绿色，但从指定身份无法读取日志，预算 Owner 也未设置。团队需要的是可安全使用的环境与可恢复工单。

Internal Developer Platform（IDP）提供稳定接口、Golden Paths 和可读状态。把它当作产品时，Platform 负责可复用抽象、标准边界和可靠性，业务团队拥有应用与数据。用受控政策给常见场景自助通道，例外通过独立审批进入有限时、可审计的流程。

**学完能判断**　设计可追踪的 account vending contract，建立提交、计划、审批、执行、独立验收与回收的状态机。区分 Terraform、AFT、ITSM 和 Kubernetes control loop 的边界。用可核对的 SLI 合同做 day-2 决策。

先修 [A09-01 Terraform](../A09-01/chapter.md)、[A09-02 Remote State/OIDC](../A09-02/chapter.md)、[A10-02 Control Tower/AFT/LZA](../A10-02/chapter.md)。

<!-- page -->

## 把自助入口当作有 SLO 的产品

![图 23.1 IDP 出入口和交付责任](figures/idp.svg)

图 23.1 的目录服务持有规范请求和状态查询。Policy 层判断 OU、所有者、数据分类、区域、网络和费用边界。执行器持有最小权限角色，只作用于选定账户/环境。独立验证器用另一身份去核对预定事实。日志、指标、审批与实验独立记录。

Request Contract 示例。数据库中保存 `request_id`、预期业务指纹与变更版本。同一个业务请求重试时，应得到指向原工单的结果，变化后的内容必须区分新版本或返回冲突。避免用用户可重复取用的环境名充当全局键。

```yaml
request_id: env-risk-0042
service: governed-nonproduction
owner: risk-platform
data_class: synthetic
target_ou: Workloads/NonProd
requested_regions: [ap-southeast-6]
budget_owner: risk-engineering
network_profile: isolated-spoke
```

表单校验保证字段可解析。策略校验检查这组字段能否组合。比如某部门虽能申请 Sandbox，却不能同时要求连生产 TGW。目录模板还应提供支持人、报错渠道与停用路径。

<!-- page -->

## Account Vending 需分清外部副作用

![图 23.2 一次请求如何跨 ITSM、Git、AFT 与验收](figures/vending.svg)

用户提交后，目录服务保存不可变请求，ITSM 用 ticket 关联风险与变更审批。GitHub 上按版本评审请求契约与策略。预检检查 account email、OU、服务配额、IAM 权限、Region、成本假设和网络地址。审批后交付服务提交 AFT account request；日志关联事务和异步执行 ID。AFT 利用 Control Tower provisioning，然后走 global customisation 与 account-specific customisation。两者由 Foundation 管理，高权步骤不跟业务模块共享凭证。

账户可查询时，已经可能产生真实外部副作用。网络挂载失败后应读取状态、核对账户及实际 attachment，补跑剩余幂等步骤。只有独立验证能确认实际账户、日志、组织策略、网络区段与 Owner 均符合交付合同。

GitHub Actions 可以做入口检测、计划与审批证据。AFT 的流水线和状态依照 AWS 支持方式管理，不能假定 GitHub job 就是 AFT executor。AFT 面向账户 provisioning 与定制，工作负载交付应有自己的流水线。 [AFT overview](https://docs.aws.amazon.com/controltower/latest/userguide/aft-overview.html) · [AFT customization](https://docs.aws.amazon.com/controltower/latest/userguide/aft-account-customization-options.html)

<!-- page -->

## 将审批绑定到执行的那一份计划

![图 23.3 请求版本、Plan 摘要与短期执行凭证](figures/approval.svg)

Plan 工作者固定 Git commit、module/provider 版本、账户/区域、state key 与 workspace，生成 `terraform plan -out=plan.bin`。将文件存到私有加密位置，记录摘要与发布元数据。向评审者提供经过敏感信息筛选的摘要。Terraform saved plan 可能包含明文敏感值，把完整 plan 或任意 JSON 输出当机密。

Risk/ITSM 审核包含预计费用、可逆性、数据影响、恢复路径和例外有效期。Apply worker 重新核对审批、提交与摘要，使用所批准的计划 `terraform apply plan.bin`。变更了计划、state serial 已变化或审批过期，停止并回到计划/审批。摘要能绑定字节和上下文，不能证明没有环境漂移。

GitHub 的环境保护和云角色 trust 同时生效。OIDC token 的 `aud` 与 `sub` 限定 repo/环境（环境模式通常在 subject 表达 environment），开环境的分支约束并限制 `id-token: write` 到所需 job。用分别授权的 plan/apply worker，生产 apply 拿短时角色。 [Saved Terraform plans](https://developer.hashicorp.com/terraform/cli/commands/plan) · [GitHub OIDC with AWS](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws)

<!-- page -->

## 用状态机决定何时可以安全重试

![图 23.4 从 REQUESTED 到 READY、失败回收与退出](figures/state-machine.svg)

| 状态 | 进入证据 | 恢复动作 |
|---|---|---|
| REQUESTED → VALIDATED | 身份、schema、组织政策、预算与 owner 可核对 | 拒绝违规参数，改正后再申请 |
| PLANNED → APPROVED | 固定版本、保存计划、风险/费用估计、批准者与期限 | 摘要变更需重审 |
| PROVISIONING → CUSTOMIZING | 账户请求有可追踪的外部 ID，网络及定制动作分步记录 | 查询实际副作用后再对齐 |
| VERIFYING → READY | 独立身份验证设施、权限、网络、账务标记 | 错误停在可重放检查点 |
| FAILED → RECOVERING | 签名状态、错误分类与最后检查点 | 只读调查，需变更时按已批计划或重新审批 |
| DECOMMISSIONING | Owner 批准、留存/依赖审查、资源清单 | 摘路由和业务入口、保留证据、随后按准入标准撤销 |

模型的 `RETIRED` 表示留存与退出验收已经完成。生产实现需要持久化、并发控制、审计及外部异步状态。本章模型不建立工作队列服务。重复请求、重复消费、部分成功和未知结果是不同故障，测试中分别看工单身份及阶段。

<!-- page -->

## Terraform 在大规模下怎么划状态边界？

以账户、环境和变更责任分隔 state。如果两个队伍独立发布，就不宜共享能修改彼此的 state。依赖通过小型接口发布，避免广泛开放 `terraform_remote_state` 访问，因为后端读者可能获取整个 state。S3 backend 可使用 `use_lockfile = true`，将 state 和 lockfile 权限分别配置。版本化能协助恢复，恢复前检查实际资源与写入者。旧 DynamoDB locking 已弃用，应按 Terraform 文档和迁移路径评估。

模块发布至私有或受控 Terraform Registry，评审版本/输入合同，固定版本并保存 provider lockfile。多账户执行用 AWS provider aliases 和明确的 `assume_role` 目标映射。后台 state 的访问身份与操作目标账户的身份独立评审。用 policy-as-code 评估 plan 及目标（Region、资源类型、公网暴露、加密和数据分类）。

**失败并非均可回滚**　应用计划发生部分写入后，先用只读观察和刷新路径定位实际/期望差。调低模块版本会引入新计划，AWS API 没有贯穿整次 apply 的事务。对可逆配置选择回退，对数据、关系和不可逆账户状态优先做 forward fix，所有新计划重新进审批。 [Terraform S3 backend](https://developer.hashicorp.com/terraform/language/backend/s3) · [Provider aliases](https://developer.hashicorp.com/terraform/language/providers/configuration)

<!-- page -->

## AFT、ITSM 与平台扩展的接缝

AFT 需要现有 Control Tower landing zone 与单独的 AFT management account。入口以批准的账户合同为界。Global 定制放所有适用账户必经的守卫和统一字段。Account-specific 定制按版本选择模块，处理网络、预算标签或业务角色。已在运行的账户应小批验证，再按测试结果释放覆盖范围。选择 AFT Region 除 Control Tower 基本端点外还需核对 CodeConnections 及依赖服务和配额。当前 AWS 公开限制列明新西兰 Region 不支持 AFT 部署，并列出 Service Catalog 区域限制。

AWS 于 2026-09-16 发布 AFT plan-only customization。它通过 `aft-invoke-customizations` 的 `plan_only` 输入执行定制计划。社区版默认可将 JSON 输出到 AFT 管理账户的加密 S3，Terraform Cloud/Enterprise 的输出导出需要相应设置。计划的读取身份仍须收紧。该功能用于定制预检，账户请求、定制发布及独立验收各自保留流程。

**异常交接合同**　记录错误分类（可重试、需人工政策例外、成本或权限拒绝），写清责任人、复审时间与可追踪的外部 ID。变更前审批对齐变更风险，事后留证要能匹配实际执行主体。Account Factory、AFT、LZA 的工具选型见 [第 18 讲](../A10-02/chapter.md)。 [Control Tower 2026 更新](https://docs.aws.amazon.com/controltower/latest/userguide/2026-all.html) · [Control Tower 配额和依赖](https://docs.aws.amazon.com/controltower/latest/userguide/limits.html)

<!-- page -->

## Day-2 的工作来源不同，验收相同

![图 23.5 日常运营从侦测进入受控变更](figures/day2.svg)

事件管理（Incident Management）恢复服务，Problem Management 确认根因并推动长期修复。Change Management 控制许可窗口和影响范围。Patch Management 要在已批准环境里做渐进升级与回退验证。漏洞整改要记录修复版本、识别范围、重扫结果及例外到期。Drift detection 只报告事实差异，remediation 依赖 approved plan。手工生产变更要回写可审查的配置并检查与期望是否兼容。

值班 readiness 包括负责人、升级路线、操作手册、证据路径和配置依赖。故障需要提供影响区间、止损动作和结果。用预期最短令牌时长、受限账户权限和专门的紧急路径保护值班。将同类事故的趋势带回 golden path 和平台 backlog，变更后重新检验 SLI 和用户路径。

**退出**　停接新流量，移除账户/环境依赖，按清单处理凭证、资源与费用。满足留存法律和政策才关闭工单。模型中仅检查独立审批和留存条件，并未删除云资源。

<!-- page -->

## SLI 分母决定仪表盘能解释什么

![图 23.6 用一条交付路径定义平台 SLI](figures/metrics.svg)

以已受理的合理请求作为分母，定义 `good = 在 30 分钟内达到 READY 且全部独立验收通过`。在 30 天内有 1,000 个可纳入请求，995 个 good，5 个 bad，SLI 是 99.5%。若 SLO 是 99.0%，错误预算 10 个，消耗 50%。审批等待是否计入，要在契约和指标维度中提前约定。请求取消、重复和策略主动拒绝分别记录，避免被忽略的取消掩盖失败。

| 指标族 | 观测方式 |
|---|---|
| 交付 | Time to Provision 的 p50/p95，Provisioning Success Rate；另量独立验收失败和超时 |
| 安全与变更 | Policy Compliance Rate、Change Failure Rate、恢复时间；定义统计窗口和“失败”事件 |
| 运营与价值 | Platform Availability（合成路径）、Developer Adoption（活跃团队占比）、Cost per Environment（明确共享摊销）、Developer Satisfaction（回应率和调查） |

不同团队及环境分层统计，关注分布与预算燃烧而非平均值。实际 SLO 需和用户共同校准。 [AWS Well-Architected Operational Excellence](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/welcome.html)

<!-- page -->

## 项目映射：哪些机制有自己的证据？

| 已实现或已读源码 | 可以迁移的思路 | 拟议 AWS 集成 |
|---|---|---|
| KPCP 的 InfraStack Reconciler、TerraformRun/ChangeApproval、计划结果及恢复路径 | 期望状态与 observed generation、审批后执行、未知结果先恢复现场 | ITSM 受理、AFT 账户事件接入、独立 Cloud Foundations 验证 |
| KPCP Terraform executor 及 runner | 已保存计划交接、执行配置、锁等待与恢复证据；结合 backend 实际可用性 | 在获准账户使用 S3 state lock、OIDC 和按账户分权 |
| DevOps Delivery 的 GitHub CI/Release、GitOps 与合成门禁 | 将发布、风险扫描、签名验证和可观测性接入 Golden Path | 用正式 AWS account lifecycle、组织策略和审计目标补齐平台合同 |

KPCP 的 managed Kubernetes Operator 是现有代码，课程映射只读固定提交。DevOps Delivery 查阅了容器安全门禁、发布合成检查和 GitOps 清单。账户申请到 AFT 的数据流、公司的真实 ITSM 人员与生产 AWS 放行责任是本教材的概念设计。

[固定 KPCP 控制器](https://github.com/miku-wwl/kube-platform-control-plane/blob/3f57b6bfc8d24eaff302ab6576d8a52f69ff3285/internal/controller/infrastack_controller.go) · [固定 KPCP executor](https://github.com/miku-wwl/kube-platform-control-plane/blob/3f57b6bfc8d24eaff302ab6576d8a52f69ff3285/internal/terraform/executor.go) · [固定 DevOps CI](https://github.com/miku-wwl/devops-delivery/blob/781d61139d1e9ec20c3b81fa2c4149d7367e6362/.github/workflows/ci.yml)

<!-- page -->

## 本地验收与 English interview practice

[请求状态机](lab.py) 配合 [测试](test_lab.py)，运行 `python -B -m unittest discover -s . -v`。7 项测试覆盖合规请求、拒绝、改计划、过期、重复、恢复、独立验收、漂移与下线。失败注入后，恢复要带有“已对账”的信号才能恢复原阶段。重复工单引用已存在的同一个对象。改变请求参数后，用同一 key 提交会出错。

1. **How does the apply worker prove it is using the reviewed plan?** Verify the immutable artifact digest, revision, context and approval expiry together before applying the saved plan.
2. **What happens when account provisioning succeeds but customisation fails?** Recover the external request and account IDs. Reconcile actual state and retry only the remaining action under its approval policy.
3. **How would you isolate state across accounts?** Give each independent unit a scoped backend key, lock and trust path. Publish narrow outputs for dependent teams.
4. **Does drift automatically justify an apply?** Classify it first. Capture the observed state, identify its owner and use a reviewed corrective plan when changes are needed.
5. **How do you measure provisioning reliability?** Count eligible requests that become independently verified READY within the target window and report exclusions separately.
6. **What belongs in account decommission evidence?** Approved owner and scope, removed dependencies, retained records and keys, last verified inventory and pending billing status.

<!-- page -->

## 练习：审批与部署都不能靠工单颜色

**题 1**　12:00 审批 Plan A，有效至 13:00。12:30 因合入新提交重新生成 Plan B。12:45 apply 选 B，需要什么？

**题 2**　AFT 请求超时，控制台已出现新账号。你怎样避免两次创建与错误解绑生产网络？

**题 3**　有 1,000 个有效请求，12 个未在时间内交付，SLO 为 99%。本周期如何处理 error budget？

**参考答案**

1. 重新评审 Plan B 的摘要、目标、state 和审批，当前有效时间不能转借。
2. 固定请求 UUID、账户识别信息与异步活动，先只读查询并比对实际账户状态。防并发，按剩余步骤核验和执行。检查失败应停在可恢复阶段。
3. SLI 98.8%。10 个坏请求是预算，消耗率 120%。依据已约定 error-budget policy 调整高风险发布，优先恢复失败最多的路径，观察改正后窗口变化。

<!-- page -->

## 官方资料与验证范围

| 机制 | 官方资料 |
|---|---|
| AWS AFT 和组织交付 | [AFT overview](https://docs.aws.amazon.com/controltower/latest/userguide/aft-overview.html) · [Provisioning framework](https://docs.aws.amazon.com/controltower/latest/userguide/aft-provisioning-framework.html) · [Customisation options](https://docs.aws.amazon.com/controltower/latest/userguide/aft-account-customization-options.html) |
| 计划、状态和权限 | [Terraform plan](https://developer.hashicorp.com/terraform/cli/commands/plan) · [Terraform S3 lockfile](https://developer.hashicorp.com/terraform/language/backend/s3) · [GitHub OIDC](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws) |
| 运维与服务目标 | [AWS Operational Excellence](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/welcome.html) · [Google SRE workbook: Implementing SLOs](https://sre.google/workbook/implementing-slos/) |

核对日期 **2026-12-05（NZDT）**。现有项目映射基于固定版本源码，模型属 `LOCAL_REPRODUCTION_VERIFIED`。Account vending、真实 KPCP-AFT 整合、跨账户 IAM 应用和生产 SLO 属于 `ARCHITECTURE_DESIGN_ONLY` 或 `NOT_TESTED`。实际 AWS 账户未进行新建和配置写入。
