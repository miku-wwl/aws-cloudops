# AWS CloudOps V2 — Enterprise Cloud Foundations

第二卷是对原 19 讲的补充，共 4 讲、55 页和 24 张 SVG，按新西兰大型企业常见的 AWS 平台职责组织。 [23 讲总目录](../README.md)

## 阅读顺序

| 讲次 | 需要能解释的工程决策 | 可编辑讲义 | PDF |
|---|---|---|---|
| 20 | 从 SAML 登录、SCIM 目录、账户分配到已有会话撤销 | [A11-01](../textbook/chapters/A11-01/chapter.md) | [身份与访问治理](../textbook/dist/pdf/A11-01_Enterprise_Identity_and_Access_Governance.pdf) |
| 21 | 追踪 BGP、TGW association/propagation、DNS 与对称检查 | [A11-02](../textbook/chapters/A11-02/chapter.md) | [混合云与多云网络](../textbook/dist/pdf/A11-02_Enterprise_Hybrid_and_Multi_Cloud_Networking.pdf) |
| 22 | 按组织与资源边界设计区域恢复、数据流及审核证据 | [A11-03](../textbook/chapters/A11-03/chapter.md) | [银行云基础平台](../textbook/dist/pdf/A11-03_Banking_Cloud_Foundations.pdf) |
| 23 | 约束账户交付、计划审批、失败恢复和平台 SLO | [A11-04](../textbook/chapters/A11-04/chapter.md) | [平台自助交付与运营](../textbook/dist/pdf/A11-04_Platform_Self_Service_and_Operational_Excellence.pdf) |

[下载 v2.0.0 合并教材](https://github.com/miku-wwl/aws-cloudops/releases/download/v2.0.0/AWS-CloudOps-V2-Enterprise-Cloud-Foundations-Handbook.pdf) · [学习资产校验清单](learning-assets.json) · [历史工程恢复](HISTORICAL_ARCHIVE.md)

## 从原有能力到企业场景

| 能力 | 原有学习基础 | V2 增量与证据 |
|---|---|---|
| Workforce access | A03-01、A03-02 的 IAM、STS 与工作负载联邦 | 组织/账户实例、SAML/SCIM、职责分离、旧会话处置。离线身份模型与获准 AWS 实例列表 |
| Hybrid network | A02 系列、A10-01 的路由、TGW、VPN 与 DNS | AWS–Azure–企业双向选路，重叠 CIDR，DNS 回路与检查路径。Python 判定及 Terraform mock |
| Regulated foundations | A00-01、A01-01、A06-01/02、A07-01 的治理、检测和恢复 | 账户职责、NZ/AU 选择、数据驻留、备份和业务接管。官方资料、有限只读及恢复模型 |
| Platform delivery | A08-01、A09-01/02、A10-02 的事故、IaC 和 AFT 概念 | 工单、幂等状态、精确计划、验收、漂移与 SLO。源码映射与 Python 状态机 |

## 练习和面试

在相应章节目录运行 `python -B -m unittest discover -s . -v`。第 21 讲还包含只使用 `mock_provider` 的 Terraform 测试。先在隔离目录执行 `terraform -chdir=terraform init -backend=false`，再执行 `validate` 和 `test`。Terraform 配置用于教学，真实资源使用应走单独授权及成本评审。

面试可用四张机制图和各讲的失败案例说明设计、诊断与取舍。可描述已运行的 Python、Terraform mock、CI 及脱敏查询范围。真实跨云线路、企业人群授权、组织级多账户治理和专项生产演练，需要在获准的实际环境中再积累经验。招聘动机来自 [ASB Careers 职位 TA0125713](https://careers.asbgroup.co.nz/jobdetails/ajid/yAocx/AWS-Platform-Engineering-Opportunities-Lead-Senior-Platform-Engineers,TA0125713.html)。

V2 的真实 AWS 验证限于只读查询，企业 SSO、真实跨云线路与生产灾备尚未现场验证。V1.1 历史实验仍为 `PAUSED`，V2 账单状态仍为 `BILLING_PENDING`。
