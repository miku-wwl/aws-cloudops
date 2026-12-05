# AWS CloudOps 学习基线

从云运维故障出发学习 AWS。第一卷介绍服务机制、配置和取证，第二卷补充企业身份、混合网络、银行云基础架构及平台交付。每讲可单独阅读正式 PDF 或可编辑源稿与 SVG。

## Volume 1 — AWS CloudOps Engineering

第 1–19 讲，共 **243 页、81 张 SVG、19 份单讲 PDF**。合集来自已校验的固定历史提交，收录第 02 讲的 V1.1 更新。 [下载 243 页合集](https://raw.githubusercontent.com/miku-wwl/aws-cloudops/cdcf7377436a5fe06cf89d809887447ac5344665/textbook/dist/AWS-CloudOps-19%E8%AE%B2-PDF%E5%90%88%E9%9B%86-2026-11.zip)

较早的 V1.0.0 正式发布对应 242 页，可用于查看历史版本。 [V1.0.0](https://github.com/miku-wwl/aws-cloudops/releases/tag/v1.0.0)

| 讲 | 编号 | 标题 | 页数 | PDF |
|---|---|---|---|---|
| 01 | A00-01 | Landing Zone：新账户如何从“能用”变成“受治理”？ | 22 | [PDF](<textbook/dist/pdf/A00-01_Landing_Zone_与_Control_Tower_4.0.pdf>) |
| 02 | A01-01 | 可靠性：怎样证明一个 API“足够可靠”？ | 18 | [PDF](<textbook/dist/pdf/A01-01_Well-Architected_与可靠性.pdf>) |
| 03 | A02-01 | VPC 路由与 NACL：同一个 VPC，为什么仍然连不通？ | 15 | [PDF](<textbook/dist/pdf/A02-01_VPC_路由与_NACL.pdf>) |
| 04 | A02-02 | 安全组：规则写对了，为什么不通？ | 12 | [PDF](<textbook/dist/pdf/A02-02_Security_Group_安全组.pdf>) |
| 05 | A02-03 | DNS 与终端节点：解析成功，为何仍超时？ | 12 | [PDF](<textbook/dist/pdf/A02-03_DNS_与_VPC_终端节点.pdf>) |
| 06 | A03-01 | IAM 与 STS：有 Allow，为何仍被拒？ | 12 | [PDF](<textbook/dist/pdf/A03-01_IAM_评估与_STS.pdf>) |
| 07 | A03-02 | 联邦身份与 KMS：为何读不到秘密？ | 13 | [PDF](<textbook/dist/pdf/A03-02_联邦身份_KMS_与_Secrets.pdf>) |
| 08 | A04-01 | CloudWatch：指标升了，为何不告警？ | 12 | [PDF](<textbook/dist/pdf/A04-01_CloudWatch_指标与告警.pdf>) |
| 09 | A04-02 | Logs Insights × EventBridge：从“查到”到“送达” | 17 | [PDF](<textbook/dist/pdf/A04-02_Logs_Insights_与_EventBridge.pdf>) |
| 10 | A05-01 | Systems Manager：没有 SSH，怎样安全地运维？ | 16 | [PDF](<textbook/dist/pdf/A05-01_Systems_Manager_无SSH运维.pdf>) |
| 11 | A06-01 | CloudTrail × Config：谁改了配置？现在还合规吗？ | 14 | [PDF](<textbook/dist/pdf/A06-01_CloudTrail_与_Config.pdf>) |
| 12 | A06-02 | 安全检测与数据保护：配置合规了，数据就安全吗？ | 11 | [PDF](<textbook/dist/pdf/A06-02_安全检测与数据保护.pdf>) |
| 13 | A07-01 | 备份恢复与灾备：备份“绿了”，为什么业务还是恢复不了？ | 11 | [PDF](<textbook/dist/pdf/A07-01_备份恢复与灾备.pdf>) |
| 14 | A08-01 | 事故响应与根因分析：从现象走到可复核的根因 | 10 | [PDF](<textbook/dist/pdf/A08-01_事故响应与根因分析.pdf>) |
| 15 | A09-01 | Terraform 计划、状态与模块：validate 全绿，为什么还不能 apply？ | 8 | [PDF](<textbook/dist/pdf/A09-01_Terraform_计划_状态_模块.pdf>) |
| 16 | A09-02 | 远程状态、OIDC 与漂移：没有长期密钥，怎样安全地 apply？ | 8 | [PDF](<textbook/dist/pdf/A09-02_远程状态_OIDC_与漂移.pdf>) |
| 17 | A10-01 | TGW、VPN 与企业 DNS：隧道 UP 了，数据库为什么还超时？ | 11 | [PDF](<textbook/dist/pdf/A10-01_TGW_VPN_与企业DNS.pdf>) |
| 18 | A10-02 | Control Tower、AFT 与 LZA：账户已经创建，为什么还不能交付？ | 11 | [PDF](<textbook/dist/pdf/A10-02_Control_Tower_AFT_与_LZA.pdf>) |
| 19 | FIN-01 | FinOps 与成本回收：Destroy 完成，为什么账单还在增加？ | 10 | [PDF](<textbook/dist/pdf/FIN-01_FinOps_成本回收.pdf>) |

## Volume 2 — Enterprise Cloud Foundations

第 20–23 讲是企业云基础平台补充教材，共 **55 页、24 张 SVG、4 份单讲 PDF**。合并教材以正式 `v2.0.0` 发布附件为准。 [下载 V2 合并教材](https://github.com/miku-wwl/aws-cloudops/releases/download/v2.0.0/AWS-CloudOps-V2-Enterprise-Cloud-Foundations-Handbook.pdf)

| 讲 | 编号 | 标题 | 页数 | PDF |
|---|---|---|---|---|
| 20 | A11-01 | 企业身份与访问治理 | 15 | [PDF](textbook/dist/pdf/A11-01_Enterprise_Identity_and_Access_Governance.pdf) |
| 21 | A11-02 | 企业混合云与多云网络 | 14 | [PDF](textbook/dist/pdf/A11-02_Enterprise_Hybrid_and_Multi_Cloud_Networking.pdf) |
| 22 | A11-03 | 银行多账户与多区域基础平台 | 13 | [PDF](textbook/dist/pdf/A11-03_Banking_Cloud_Foundations.pdf) |
| 23 | A11-04 | 平台自助交付与运营卓越 | 13 | [PDF](textbook/dist/pdf/A11-04_Platform_Self_Service_and_Operational_Excellence.pdf) |

## Complete Learning Baseline

现行 `main` 保留 **23 讲、298 页、105 张 SVG、20 项 Python 测试和 4 项 Terraform Mock 测试**。CI 核对单讲与两卷完整下载、章节链接、实验和依赖，并执行凭据扫描。更早的工程证据、实验目录及出版工具可从固定归档恢复。 [源稿导航](textbook/README.md) · [V2 阅读与实验](docs/enterprise-foundations.md) · [历史工程归档](docs/HISTORICAL_ARCHIVE.md) · [出版校验清单](docs/learning-assets.json)

V1.1 历史现场实验保持 `PAUSED`。V2 的真实 AWS 验证限于只读查询，企业 SSO、真实跨云线路与生产灾备尚未现场验证。V2 账单状态仍为 `BILLING_PENDING`。

教材与示例采用 [Apache 2.0](LICENSE)。
