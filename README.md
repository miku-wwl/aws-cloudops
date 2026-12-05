# AWS CloudOps 工程教材

AWS CloudOps 的 19 讲以云运维故障为线索，结合机制图、配置和诊断演算。先阅读对应章节与正式 PDF，再用隔离环境中的代表性配置检查假设。

## 学习入口

- [PDF 合集](<textbook/dist/AWS-CloudOps-19讲-PDF合集-2026-11.zip>)与[各讲 PDF](textbook/dist/pdf/)。
- [可编辑章节与图稿说明](textbook/README.md)。
- [归档 Release、恢复命令及历史离线验证](docs/HISTORICAL_ARCHIVE.md)。

[V1.0.0 正式 Release](https://github.com/miku-wwl/aws-cloudops/releases/tag/v1.0.0) 对应 242 页。上面的现行合集为 243 页，收录第 02 讲的 V1.1 更新。

## V2 企业云基础平台补充教材

新增第 20–23 讲，覆盖企业身份治理、混合云网络、银行多账户与多区域设计、平台自助交付。第 1–19 讲与正式 PDF 保持原冻结版。

[四讲与实验入口](docs/enterprise-foundations.md) · [下载 V2 合并教材](textbook/dist/AWS-CloudOps-V2-Enterprise-Cloud-Foundations-Handbook.pdf)

## 19 讲目录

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

## 当前离线验证

[Terraform 示例](<textbook/chapters/A09-01/labs/02-state-backend/>)保留原始 mock 测试。CI 还核对正式 PDF、合集、课程引用与远端归档标签，并扫描凭据。

## 状态与许可

V1.1 为 **PAUSED**。第 02 讲留有已完成的真实 AWS 故障注入、恢复和清理证据。第 03 讲的 V1.1 现场实验已取消。

教材与示例采用 [Apache 2.0](LICENSE)。
