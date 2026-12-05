# 企业身份与访问治理

<!-- page -->

## SSO 显示成功，生产账户在哪里？

> **企业故障场景**　09:05，风险团队的值班工程师完成 Microsoft Entra ID 的多因素认证，能打开 AWS access portal，却看不到生产账户。交接人员离职后，审计仍发现旧角色调用。两个现象可以同时成立，因为认证、目录同步、账户分配和已签发凭证各有自己的状态。

先区分四个观察点。Entra 的登录日志回答“这是谁”。Identity Store 回答“他是谁、属于哪些组”。Account Assignment 回答“他在什么账户里可以选择哪种权限”。AWS API 的授权结果回答“这个临时会话可以对哪个资源执行哪种操作”。第一步成功的证据无法替代后三步。

**学完能判断**　从「看不到 AWS 应用」「看不到目标账户」「有卡片但取不到凭证」「已取凭证但 API 403」定位到责任边界。画出 SAML 和 SCIM 各自的时序。为入转离、紧急访问和审计设计可以验证的完成条件。

先修 [A03-01 IAM / STS](../A03-01/chapter.md) 和 [A03-02 Federation / KMS](../A03-02/chapter.md)。本章聚焦员工治理链，工作负载仍使用独立角色和短期凭证。

**验证口径**　官方机制和本地模型均已核对。真实 AWS 仅验证调用身份与可列举的 Identity Center 实例范围。示例组织、用户和参数均为教学设定。

<!-- page -->

## 两条身份链共享资源边界

![图 20.1 企业员工身份与工作负载身份的所有权](figures/workforce.svg)

图 20.1 中，HR 或治理系统确认人员与职责，Entra 提供认证及配置源，IAM Identity Center 持有可分配的用户和组，账户持有实际角色。虚线表示生命周期配置。一个 CI runner 使用 OIDC 换角色凭证，应用使用计算资源的工作负载角色。员工组变更不应使流水线或应用失去业务身份。

**企业设计选择**　集中管理多个 AWS 账户及 AWS access portal 的账户访问，使用 Organization Instance。Account Instance 适合单账户支持的应用场景，可与 Organization Instance 并存，其功能边界不包含为员工提供 AWS 账户访问。检查实例的 ARN 所处 Region、受管账户范围、Identity Source 和 delegated administrator 权限后再解释 API 结果。

将职责同时画到组织图上：Identity 团队管理身份源，Platform 管账户和权限集，业务资源 Owner 批准数据权限，Security 复核高权访问。工作负载角色 trust 审查由应用交付路径负责，人的生命周期由 HR 与授权 Owner 负责。 [实例类型](https://docs.aws.amazon.com/singlesignon/latest/userguide/identity-center-instances.html)

**小型对照**　当员工终止合同，验证该组无法再取得风险账户角色。同一时刻用预先批准的只读流水线探针验证它仍可取自己的工作负载角色。如果两者同步失败，优先检查是否把独立主体错误地绑定到了同一个生命周期或审批依赖。

<!-- page -->

## SAML 处理一次认证交换

![图 20.2 SP 发起的 SAML 浏览器交换](figures/saml.svg)

图 20.2 假设用户从 AWS access portal 发起访问。服务提供方（SP）把浏览器引到外部 IdP；Entra 应用对用户执行登录及条件访问，随后浏览器将签名的 SAML Response POST 到 Assertion Consumer Service（ACS）。接受断言后，Identity Center 还要用匹配的 Subject 映射已预配身份。

排查签名时核对 IdP 元数据、当前签名证书、轮换窗口和应用选中的租户。排查断言时定位 Issuer、Audience、Destination/Recipient、NameID 和 NotBefore/NotOnOrAfter。所谓“断言过期”可能来自时间偏差。记录失败时间和相关 ID，由 IdP 管理员检索受限日志，避免把断言体和短期凭证放进工单。

例子：用户在 Entra 家页上看得到 AWS 应用，点击后 AWS 拒绝断言。先比较 tenant/app 与 ACS；同步组的频率在这一阶段无法解释签名拒绝。 [Entra SAML 集成](https://learn.microsoft.com/en-us/entra/identity/saas-apps/aws-single-sign-on-tutorial)

<!-- page -->

## SCIM 是独立的目录生命周期

![图 20.3 配置建档、组更新与去配置](figures/scim.svg)

图 20.3 的调用发生在用户访问之前或之后。配置服务以 SCIM 2.0 API 同步用户、组及支持的成员关系。首次全面同步与增量周期有不同延迟，应用的 assignment scope、属性映射、组配置和 token 生命周期共同决定对象何时可见。要使用支持且稳定的映射，并随改姓、邮箱迁移和 UPN 变更验证关联。

**两个可分离的条件**　SAML 完成联邦认证，SCIM 配置身份对象及组成员关系。SCIM 已建档时，失效的 SAML 断言仍会被拒绝。已完成 SAML 时，组未同步仍可能拿不到账户分配。不同 IdP 的 group scoping 和嵌套组支持各异，应使用真实配置和日志验证，不能把目录层的继承按原样投射到 AWS。

诊断顺序：在 Entra provisioning log 定位单个用户，检查 provisioning scope、SCIM endpoint 和 token、属性/匹配错误、quarantine 和同步时间。再在 AWS 看 Identity Store 的用户和组、以及账户分配的异步状态；避免重建同一个用户名导致分配留在旧对象标识。 [Entra SCIM 配置](https://learn.microsoft.com/en-us/entra/identity/saas-apps/aws-single-sign-on-provisioning-tutorial)

<!-- page -->

## 一张账户卡片如何变成 API 请求

![图 20.4 分配到 AWS API 的授权链](figures/authorization.svg)

图 20.4 中，Account Assignment 用 **(principal, AWS account, permission set)** 表达。Permission Set 是权限模板，实例向目标账户预配 `AWSReservedSSO_…` IAM 角色。选择账户及角色后，访问门户或 CLI 可获取相应的临时角色凭证。帐户卡片可见只证明门户能列出分配，取凭证仍依赖角色及预配状态。

将权限集变更视为跨账户配置发布。对已有账户核对 provisioning 状态和版本，检查引用的 customer managed policies 及 permissions boundary 是否已存在于目标账户，名称和路径是否匹配。通过 IaC 作正确更新，让 Identity Center 管理生成角色。若保留角色 ARN 的资源策略引用，删除最后一个分配可能使生成角色被删除，重建后后缀变化。关键 KMS/EKS 等入口规划独立恢复角色并审查受限的引用策略。

账户切换优先分配目标账户权限集。如果另用 `AssumeRole` 进行跨账户访问，需要授权和目标角色 trust 的共同配合，并按角色链规则管理会话有效期。 [权限集与角色引用](https://docs.aws.amazon.com/singlesignon/latest/userguide/referencingpermissionsets.html)

<!-- page -->

## 判断权限上限与资源例外

对常见的成员账户身份策略路径，先判定 session 是否有效，随后检查角色身份策略、permissions boundary 与适用 SCP 是否均允许操作，以及是否有显式 Deny。SCP 约束组织内主体的最大权限，boundary 约束 IAM 实体的最大身份策略权限。它们是边界。IAM 或适用的资源授权仍需要提供 Allow。

| 现象 | 先取的证据 | 判断方法 |
|---|---|---|
| 凭证能用，读风险报表失败 | 操作、资源、Region、会话角色、授权上下文 | 查角色策略、boundary、资源策略、KMS key policy 与适用组织策略 |
| 同权限集只有生产失败 | 目标账户实际角色和 OU 上的有效 SCP | 先对齐目标 Region、作用域与条件，再看预配偏差 |
| 跨账户访问失败 | 角色信任关系和 caller 策略，或资源策略与主体权限 | 分清 `AssumeRole` 请求和之后的资源请求 |

全量 IAM 求值还受 principal 类型、同账户资源策略直接授予 user 或 session、session policy、RCP、服务策略等影响。不能把教学用的三项交集套给每一种资源授权。显式 Deny 优先。诊断 KMS 等服务还应查看该服务自己的策略模型和适用条件。模拟器有覆盖边界，结果需结合实际上下文。 [IAM 求值](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html) · [模拟器限制](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_testing-policies.html)

<!-- page -->

## ABAC 把身份属性变成访问条件

当业务团队扩大时，继续为每个项目复制一组权限集会放大预配和审核成本。可以让可信属性映射为 session tag，策略按资源标签求值。下面用角色身份策略的一个片段示意。实例范围和标签写入权限还需独立约束，示例省略策略外层和实际命名。

```json
{
  "Effect": "Allow",
  "Action": "ec2:StartInstances",
  "Resource": "arn:aws:ec2:ap-southeast-2:*:instance/*",
  "Condition": {
    "StringEquals": {
      "aws:ResourceTag/Team": "${aws:PrincipalTag/Team}"
    }
  }
}
```

上式的条件值使用 `${aws:PrincipalTag/Team}`，该值必须来自受治理的来源属性。教学场景中，队员 session tag 为 `Risk` 时可启动同标签实例。标签为空、来源映射错、大小写不一致或资源缺标签时，都要纳入验证。另设策略禁止用户随意改这类授权标签，并为创建动作设计 request tag 和 tag keys 规则，否则可借修改标签越过边界。

评审时给出反例：同一个用户转组，但原会话仍带旧的 session tag。变更授权属性会影响之后签发的凭证，不能以此推断所有旧会话已停止。 [IAM Identity Center ABAC](https://docs.aws.amazon.com/singlesignon/latest/userguide/abac.html)

<!-- page -->

## Joiner、Mover、Leaver 的完成条件

![图 20.5 面向证据的 JML 生命周期](figures/lifecycle.svg)

图 20.5 把人员事件与权限事件用同一 correlation key 串联。Joiner 先确定受雇状态和资源 Owner，按角色登记最小权限。审批产品或 ITSM 写下工单、批准人和有效期。随后验证身份对象、组、分配和必要的只读动作。Mover 要比较旧权限集合与新职责，先审查职责冲突再清理残留。如果“移出交易事件响应组”与“加进审计只读组”并发，交付证据必须显示最终有效集合，而非仅两次请求成功。

Leaver 的收尾包括企业登录关闭、目录同步确认、AWS 分配回收、有效会话调查，以及高风险情形中按预置 runbook 撤销或阻断。Access review 用真实权限、已过期例外及业务 Owner 归属做对账。SailPoint 或 Entra ID Governance 可承接流程、审批、访问复核，最终授权仍取决于各系统执行的状态。

<!-- page -->

## 员工离职后还有两只时钟

**时钟一**记录 access portal / IdP 的登录、设备或令牌会话，其中浏览器登出影响门户交互。**时钟二**记录目标账户的 IAM 角色临时凭证。禁用 IdP、撤销门户会话、移除 Account Assignment 与阻断已签发角色会话是不同动作。

假设 08:55 签发一小时角色凭证，09:10 确认用户离职。若旧凭证没有遇到有效拒绝，演练窗口仍可延伸至 09:55。短 Session Duration 降低最大暴露时间。Identity Center 权限集的 AWS 账户会话时长按 AWS 文档配置，通常是 1–12 小时，独立于 access portal 的会话设置。

对 AWS Identity Center 权限集角色，预先设计可被快速使用的针对性 deny（AWS 指南用可唯一识别用户的上下文），确认覆盖成员账户、例外与传播时间，再检查实际后续调用。不要给共享生成角色例行附加大范围撤销策略。若需要撤销普通 IAM 角色会话，应先明确这种做法对同一角色其他会话的影响。

**高风险撤销顺序**　按 AWS 指南对受影响角色应用预置拒绝，回收分配，结束门户会话，再完成关闭身份源。使用 Identity Center 自带目录时，指南要求先删门户会话再停用目录用户。该方案须保留拒绝到可能签发的旧会话全部过期，AWS 示例为至少 12 小时。用事件发生时间和被拒绝的操作作为证据。

**证据上限**　除时间线外，保留被允许和被拒绝的 AWS API 事件或探针。CloudTrail 事件到达有延迟，且数据事件需要预先选择记录。 [撤销用户访问](https://docs.aws.amazon.com/singlesignon/latest/userguide/revoke-user-permissions.html) · [撤销前置条件](https://docs.aws.amazon.com/singlesignon/latest/userguide/prereqs-revoking-user-permissions.html)

<!-- page -->

## IdP 不可用时的紧急路径

![图 20.6 紧急进入与审计走独立故障域](figures/break-glass.svg)

图 20.6 中，紧急通路的认证和批准依赖不能全部落在失效的企业 IdP 上。为紧急角色设计可单独保护的入口、硬件 MFA、最小动作和定期演练。只有满足组织的风险接受与双人授权才启用。管理账户 root 保持独立保护与必要操作边界，日常救援使用预置的受控角色。紧急进入、凭证使用、CloudTrail 与报警投递都要演练，包括常用身份流程停用的场景。

IAM Identity Center 已支持为满足条件的 Organization Instance 引入多 Region 能力。Region 级持续性与外部 IdP 故障是两件事。额外 Region、multi-Region customer managed KMS key、IdP 响应/ACS 以及 workforce portal 指引都需要审核。可用功能、受支持区域和 token 创建时点按当前文档核对。 [多 Region 前置条件与复制](https://docs.aws.amazon.com/singlesignon/latest/userguide/replicate-to-additional-region.html)

<!-- page -->

## 现场诊断从失败点逆向追踪

| 观察 | 按顺序取证 | 下一步 |
|---|---|---|
| Entra 里有用户，AWS 应用不可见 | 应用是否对用户或组分配，portal URL 是否正确 | 找应用 Owner 复核应用范围 |
| SAML 被拒绝 | 登录日志、时钟、ACS、Audience、证书 | 修复配置漂移后单用户重测 |
| SAML 完成，目录无对象 | Provisioning scope、SCIM 错误、属性映射与同步任务 | 先处理单对象错误及关联标识 |
| 已有组，目标角色不显示 | 检查组对象 ID、Account Assignment、身份源和账户 | 修复错误的组或实例引用 |
| 卡片在，无法取凭证 | 账户开通状态、permission set provisioning、目标角色附件 | 取异步结果，避免猜策略 |
| 有凭证，API 403 | caller、资源、运算上下文、SCP 或 KMS 拒绝 | 在正确账户用最小权限复核 |
| 人员离职后仍有 API 事件 | 事件发生时间与投递时间、STS 到期、session context | 区分离职前事件延迟和后续请求 |
| IdP 无响应 | 验证独立通路、报警负责人及事后日志 | 安全审查后恢复常规路径 |

除了错误消息，记录 UTC 时间、请求 ID、目标账户（工单按权限脱敏）和发生在哪条链。将身份系统事件、生成角色的会话及 AWS API 操作用时间和不可变身份标识关联。共享显示名和自由手写邮箱容易误匹配。

<!-- page -->

## 本地实验：四次失败有四个不同原因

运行所在章节的 `python -B -m unittest discover -s . -v`。实现见 [lab.py](lab.py)，断言见 [test_lab.py](test_lab.py)。Python 不访问目录、IdP 或 AWS API。`decision` 只接收已判定好的角色、boundary 与 SCP 布尔量。

| 对照 | 唯一改变量 | 本地可见结果 |
|---|---|---|
| 身份存在 | SCIM 组从 risk-oncall 切为 billing | 目标角色从卡片集合消失 |
| 断言有效 | 固定目录，令 SAML 判定失败 | 账户集合为空 |
| 用户离开 | 在有效 session 的中途移除目录用户 | 新凭证取用失败，旧凭证在自然到期前仍可通过模型 |
| 紧急阻断 | 在未过期状态设置有效组织 deny | 返回 `ORGANIZATION_DENY` |
| 正常过期 | 将当前时间推到到期边界 | 返回 `SESSION_EXPIRED` |

先把第三行画成一条时间线，再改测试中的签发时间和有效期。解释为什么模型既能证明“无法签发下一把钥匙”，也能让“上一把钥匙继续有效”。本轮通过 5 项离线断言，当前 AWS 凭证在两处已查询区域没有列到可见的 Identity Center 实例。该结果不判断其他 Region、组织与租户，也未验证任一真实员工会话撤销。

<!-- page -->

## English interview practice

1. **SSO works, but the production account is missing. Where do you start?** Check the Identity Store user and relevant group, then resolve the exact principal–account–permission set assignment and its provisioning status.
2. **Why do SAML and SCIM both appear in the integration?** SAML conveys an authentication assertion. SCIM manages user and group representations and supported membership changes on a different clock.
3. **How would you offboard a privileged responder?** Block new sign-ins, reconcile group and account assignments, assess issued role sessions and apply the pre-approved targeted deny if needed. Verify the outcome in evidence.
4. **Can an SCP or a permissions boundary grant access?** They constrain maximum permissions. Look for the granting policy, service/resource policy behavior, applicable conditions and explicit deny.
5. **How do you limit ABAC privilege escalation?** Trust managed attributes, separate authorization-tag updates from ordinary access, and test absent, mistyped and stale session tags.
6. **What makes break-glass trustworthy?** Separate the authentication failure domain, require controlled activation and hardware MFA, constrain the emergency role, alert on use and regularly verify recovery.

<!-- page -->

## 练习：用最少证据排除最多假设

**题 1**　Ana 出现在 Identity Store，门户空白。列出最有判别力的三项证据。

**题 2**　09:00 签发四小时 AWS 角色，09:40 账号被禁用并从组移除。没有追加拒绝或其他撤销，教学模型的残留窗口有多长？添加有效 deny 后需要什么证据？

**题 3**　一个团队把生成的 `AWSReservedSSO_…` 全 ARN 硬编码在恢复所用的资源策略中。重建分配后值班人员无法恢复。画出依赖链并给出风险降低方案。

**参考答案**

1. 先确定当前实例与 portal URL，再核对目标组的实际对象 ID 与有效成员资格，最后确认主体、目标账户、Permission Set 的分配和 provisioning 成功。身份对象存在排除了“未建档”这一种原因。
2. 到 13:00 还有 3 小时 20 分。有效拒绝需在适用账户和操作上下文验证；收集变更时点、前后受控 API 结果及审计日志，区分日志到达时间。
3. 权限集分配驱动生成角色，最后一个分配消失可触发删除。恢复入口使用独立且受控角色，复核用到角色 ARN 的 KMS、EKS 或其他资源入口，按 AWS 指南管理匹配策略。

<!-- page -->

## 官方资料与验证范围

| 要复核的问题 | 官方资料 |
|---|---|
| 实例类型和权限集的边界 | [Identity Center instances](https://docs.aws.amazon.com/singlesignon/latest/userguide/identity-center-instances.html) · [Permission sets](https://docs.aws.amazon.com/singlesignon/latest/userguide/permissionsetsconcept.html) |
| 员工认证与身份配置 | [External IdP](https://docs.aws.amazon.com/singlesignon/latest/userguide/manage-your-identity-source-idp.html) · [Microsoft Entra SAML](https://learn.microsoft.com/en-us/entra/identity/saas-apps/aws-single-sign-on-tutorial) · [Microsoft Entra SCIM](https://learn.microsoft.com/en-us/entra/identity/saas-apps/aws-single-sign-on-provisioning-tutorial) |
| 已签发凭证如何处置 | [AWS session duration](https://docs.aws.amazon.com/singlesignon/latest/userguide/howtosessionduration.html) · [Revoke user access](https://docs.aws.amazon.com/singlesignon/latest/userguide/revoke-user-permissions.html) |
| 多 Region 与外部身份故障 | [Multi-Region IAM Identity Center](https://docs.aws.amazon.com/singlesignon/latest/userguide/multi-region-iam-identity-center.html) · [Emergency access](https://docs.aws.amazon.com/singlesignon/latest/userguide/emergency-access.html) |
| 组织及资源权限求值 | [IAM policy evaluation](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html) · [AWS Security Reference Architecture](https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture/welcome.html) |

覆盖状态为 `OFFICIAL_DOCUMENTATION_VERIFIED`、`LIVE_AWS_READ_ONLY_VERIFIED`（调用身份和可见实例列表）及 `LOCAL_REPRODUCTION_VERIFIED`（5 项模型测试）。企业 Entra tenant、SCIM、实际 Permission Set provisioning 与 session 撤销为 `NOT_TESTED`。生产紧急通路属于 `ARCHITECTURE_DESIGN_ONLY`。

现行端点与组织选项核对日期为 **2026-12-05（NZDT）**。涉及真实租户或组织的操作须依据其本身的批准、日志范围与访问政策。
