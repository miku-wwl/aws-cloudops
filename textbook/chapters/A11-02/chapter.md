# 企业混合云与多云网络

<!-- page -->

## 隧道显示 UP，订单 API 仍然超时

> **企业故障场景**　从企业数据中心到 AWS 的主线路维护。VPN 两条 tunnel 显示 UP，Azure 的健康仪表盘也是绿色。风险分析服务能解析账务 API，TLS 连接却超时，且故障只影响部分网段。

“连接正常”必须加主语。物理连接或 IPsec 活着，控制面可能尚未接收业务前缀。前缀存在，转发表可能挑了另一条路。选到一条路，也可能只走通了 SYN。企业级诊断同时检查源地址、目的地址、两端选路和安全设备状态。

**学完能判断**　按路径证明一次双向会话，区分通用 BGP 与 AWS/Azure 的产品路由规则。比较 Direct Connect 与 VPN 的双线路策略。设计可管理重叠地址、递归 DNS 和状态防火墙的分区网络。

先修 [A02-01 路由与 NACL](../A02-01/chapter.md)、[A02-03 DNS](../A02-03/chapter.md) 与 [A10-01 TGW/VPN/DNS](../A10-01/chapter.md)。当前场景是参考架构。CLI 盘点针对实际读取范围，切换及关联关系分别由 Python 模型和 Terraform mock 验证。

<!-- page -->

## 三个网络域要各自拥有入口

![图 21.1 企业数据中心、AWS 与 Azure 的边界](figures/hybrid.svg)

图 21.1 中，AWS Network Account 持有 Transit Gateway（TGW）、共享解析和 inspection VPC。工作负载账户拥有 VPC 与本地路由，在跨账户共享合同下接入。Azure 可以用客户管理的 hub-spoke，也可以选择 Azure Virtual WAN 管理型 hub。Azure 的 VNet peering 默认不具备任意传递能力。选 hub 模式时要先列明谁拥有 UDR、网关传播与诊断日志。

数据中心边界提供 BGP、物理/隧道冗余和企业 DNS。AWS 与 Azure 经企业 WAN 或受控互联交换批准前缀。把 prod、nonprod 与 shared services 当作不同信任区，单独定义允许的流量方向。在中心汇聚后仍要限制东西向传播与公网出口，并为共享解析器和检查链保留容量及变更责任人。

**验收问题**　如果只改一个 shared services attachment，哪些区段的正向或返回路径会受影响？把清单按入口路由表和传播路径写出来，才能在发布前估出故障域。

<!-- page -->

## 主备线路必须能独立退让

![图 21.2 主线路和加密备路的选择边界](figures/redundancy.svg)

Direct Connect（DX）连接进入 AWS 网络。Private VIF 用于私有 VPC 连接，可经 Direct Connect gateway 对接 virtual private gateway。Transit VIF 经 Direct Connect gateway 对接 TGW，用于多个 VPC 的中转。Site-to-Site VPN 可以是另一个 TGW attachment，使用两条 tunnel。Azure 的对应企业连接常用 ExpressRoute 与 route-based Azure VPN Gateway。DX 私有链路不自动提供 IPsec，加密方案要按连接类型和合规要求检查。

客户侧可调 BGP local preference 控制向云方向。AWS 侧由相应 DX 或 TGW 规则控制从云返回。使用 DX path preference communities 的方案先核对适用 VIF 与方向。若备路一直发布更具体前缀，备路在部分地址会先被命中。若 TGW 为相同前缀留了静态路由，它可能阻止动态备路接管。

线路冗余要测最后一公里、电源和机房是否独立。演练同时记录一个控制面时间和一个业务请求时间。 [DX VIF 类型](https://docs.aws.amazon.com/directconnect/latest/UserGuide/WorkingWithVirtualInterfaces.html) · [Azure ExpressRoute 与 VPN 共存](https://learn.microsoft.com/en-us/azure/expressroute/how-to-configure-coexisting-gateway-portal)

<!-- page -->

## BGP 是候选路径，FIB 决定数据包去向

![图 21.3 宣告、撤销和双侧收敛](figures/withdrawal.svg)

BGP 邻居交换 NLRI 和路径属性，AS（Autonomous System）由 ASN 区分。AS_PATH 可帮助判断路径和抑制 AS 环路。Local Preference 通常表达同一 AS 内出站偏好，越高越优先。MED 通常只在相同相邻 AS 的可比候选间偏向较小值，具体排序与实现、配置相关。Prefix Filter 决定哪些候选可进出边界，需显式约束能宣告的 CIDR 与长度。

控制面为同一前缀选择候选路径。多个已安装前缀覆盖同一地址时，转发查找先看最长前缀。`10.80.4.8` 命中 `10.80.4.0/24`，即使 `10.80.0.0/16` 的出口更便宜。撤销主线路的同一前缀后，备用候选被重新选中。两端观测时间可不同，收敛期间 SYN、SYN-ACK 可能分别走不同路径。

记录 `t_withdraw`、`t_fib_forward`、`t_fib_reverse`、`t_first_good_request`，用最后一个时间给业务恢复计时。 [FRRouting BGP route selection](https://docs.frrouting.org/en/latest/bgp.html)

<!-- page -->

## 路由优先级要写出产品和观察点

| 观察点 | 两条路径如何竞争 | 适用范围 |
|---|---|---|
| AWS VPC subnet route table | 先最长前缀。常见相同目标的静态/传播对照，文档列出静态优先及 prefix-list、local route 等具体规则 | VPC 查表 |
| AWS TGW route table | 先最长前缀。等前缀静态高于传播。只比较从 DX Gateway 和 BGP VPN 传播来的同前缀时，DX Gateway 优先 | 产品层 attachment 优先级先判定 |
| Azure VNet effective routes | 最长前缀。通常的同前缀选择中 UDR 高于 BGP，高于 system；另有 VNet、peering、service endpoint 等例外 | 关注 VM 网卡实际生效表 |
| Azure Virtual WAN hub | 核对 hub routing preference（ExpressRoute、VPN、AS Path）及该模式下同前缀决策和静态规则 | Managed hub 独立策略 |

在 DX 主线、VPN 备路设计中，先在两边证明同一业务前缀可见，再分别检查 VPC、TGW、DX 和 Azure 实际查表点。只有主路径撤销时，接管测试才有判别力。 [AWS VPC route priority](https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html) · [TGW route evaluation](https://docs.aws.amazon.com/vpc/latest/tgw/how-transit-gateways-work.html) · [Azure VNet routing](https://learn.microsoft.com/en-us/azure/virtual-network/virtual-networks-udr-overview) · [Virtual WAN hub preferences](https://learn.microsoft.com/en-us/azure/virtual-wan/about-virtual-hub-routing-preference)

<!-- page -->

## TGW 中入站查表和候选传播是两根线

![图 21.4 Association 选择查询表，Propagation 决定可见路由](figures/tgw.svg)

图 21.4 让 prod attachment 关联 prod 表。来自 prod VPC 的包进入 TGW 时查该表。同时将 shared prefix 传播到 prod 表供 prod 使用。一个 attachment 可向多个表传播，但 association 只有一张表。若要共享服务回包，shared attachment 自己的关联表也要有到 prod 的路径。先在 VPC subnet 表把目的 CIDR 指向 TGW，再查 TGW 的入站关联表。

**失效例子**　将 nonprod 任意传播到 prod 表后，可能获得更具体的旧测试路由，生产流量开始绕开原检查链。变更计划列出「哪个 attachment、哪张 ingress 表、哪些前缀、哪个 next hop」，并包含 prod、nonprod、shared 三方向反例。

记录最佳路径来自静态配置、VPC attachment、BGP VPN 或 DX Gateway，区分撤销路由和取消 attachment。 [TGW 工作机制](https://docs.aws.amazon.com/vpc/latest/tgw/how-transit-gateways-work.html)

<!-- page -->

## 管理 CIDR 时先决定冲突归谁

示例分配 AWS `10.80.0.0/16`、Azure `10.96.0.0/16`、企业园区 `10.10.0.0/16`，各域按隔离单元分配子网。申请单包含 owner、范围、地址族、用途、去向、聚合父网段、冲突检测与释放策略。

| 选择 | 解决的问题 | 代价或边界 |
|---|---|---|
| AWS VPC IPAM + AWS RAM | 组织分配地址块，按受支持的资源类型和账户共享池或网络能力 | RAM 共享不会自动授权路由或跨账户修改 |
| Azure Virtual Network Manager IPAM | 管 Azure VNet 的 CIDR 池、分配和委托 | GA 有区域除外项。跨云池需共同对账 |
| 重编号 | 根本移除前缀歧义 | 需迁移、DNS/客户端调整及双写窗口 |
| 受限 NAT 或应用代理 | 临时隔离重叠域，只代接必要流量 | 换地址影响源身份与审计，需设退出期限 |

同一个互联路由域中两侧都用 `10.80.0.0/16` 时，单靠改 BGP 偏好无法唯一表达目的网络。选有状态代理时要测试双边地址映射和返回路径。 [AWS VPC IPAM](https://docs.aws.amazon.com/vpc/latest/ipam/what-it-is-ipam.html) · [Azure IPAM 及地区边界](https://learn.microsoft.com/en-us/azure/virtual-network-manager/how-to-manage-ip-addresses-network-manager)

<!-- page -->

## DNS 是查询转发，连接是另一条路径

![图 21.5 分区名称的条件转发和循环风险](figures/dns.svg)

AWS 内查询另一个私有域时，由 VPC Resolver 按最具体的匹配规则将查询送到 outbound endpoint，再指向企业 DNS 或 Azure DNS Private Resolver 的 inbound 地址。从企业查询 AWS Private Hosted Zone，企业 DNS 把指定 suffix 定向到 Route 53 inbound endpoint，关联 VPC 由 Resolver 提供对应视图。Azure 对方向相反的调用也用 inbound/outbound 和 ruleset 的相应职责。

Split-horizon 的同名记录可能在办公网、AWS 和公网得到不同结果。规划唯一的后缀所有者。诊断记录 `qname`、查询来源、回答的 resolver、答案与 TTL、随后 TCP 的目标和返回地址。若 `corp.example` 两侧都转给对方，断开错误规则前从两边记录查询链和 SERVFAIL/超时。给子域更具体规则时重新评估回路。

端点本身有成本及网络依赖。教学图未创建收费 endpoint。 [Route 53 VPC Resolver](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver.html) · [Azure DNS Private Resolver](https://learn.microsoft.com/en-us/azure/dns/dns-private-resolver-overview)

<!-- page -->

## 集中检查要同时拿到正向与回程

![图 21.6 防火墙状态需要同一检查点](figures/inspection.svg)

图 21.6 中，正向请求经过检查 VPC 的 endpoint A，返回在另一条路经 endpoint B。B 没有看见起始连接，可丢弃回包。对支持的 TGW VPC appliance attachment，appliance mode 用于保持该流的 AZ 亲和性。跨两个独立 TGW、错误 VPC 路由、绕过 endpoint 或两套 firewall 实例无共享状态，均需要单独修复。

东西向代表两个内部信任区之间的流量。南北向跨企业边界，比如通过 central egress 上公网。按目的区段画正反两条路径，明确 stateful firewall、NAT 与 TLS 终止在哪个阶段改变五元组。AWS Network Firewall 和 Azure Firewall 要按所属 VPC/VNet、跨 AZ 路由、对等/Hub 方式核对。

在源头、检查点和目的端对同一次连接记录相同条件的时间与五元组，必要时记录 NAT 映射。 [AWS central inspection](https://docs.aws.amazon.com/network-firewall/latest/developerguide/architectures.html) · [Azure Firewall hub-spoke](https://learn.microsoft.com/en-us/azure/firewall/tutorial-hybrid-portal-policy)

AWS 文档另有 TGW 直接连接 Network Firewall 的部署方式，其 firewall attachment 的 appliance mode 始终启用，AZ 仍受 TGW 可用范围约束。图中的路径为传统 inspection VPC 方案。两种方案的路由表和费用在设计评审分别核对。 [TGW-attached firewall](https://docs.aws.amazon.com/network-firewall/latest/developerguide/tgw-firewall-considerations.html)

<!-- page -->

## 生产故障的最短取证顺序

| 症状 | 取证 | 收紧假设 |
|---|---|---|
| VPN tunnel UP，TCP 失败 | BGP 邻居、收发前缀、两端 FIB、SYN/SYN-ACK | 区分控制面存活和应用会话 |
| 邻居 established，业务前缀为空 | Advertised/received routes、前缀过滤与 allowed prefixes | 错误过滤可表现为“只活不通” |
| DX 维护后部分网段可用 | 子网最长前缀、TGW 静态路由、VPN 备路与回程 | 用命中和未命中的地址对照 |
| AWS 与 Azure CIDR 重叠 | IPAM 记录、源/目的网络身份、冲突 FIB | 先隔离，再选重编号或代理 |
| 正向通，回程错 | 实际源 IP、返回入口及当时 FIB | 核对 next hop 和 NAT 合同 |
| DNS 成功，端口超时 | 解析地址与双向连接、SG/NACL/Firewall | 检查同名视图及 IP 路径 |
| DNS 偶发 SERVFAIL | 条件转发图、TTL 与 query log | 查跨云同一后缀发送两次 |
| 集中防火墙丢回包 | 五元组与正/反检查路径 | 找到不对称 AZ/attachment |
| 传播变更影响生产 | before/after route 表、来源、前缀 | 冻结改动，按范围恢复 |

安全组有状态，NACL 无状态。需考虑临时端口与方向。把 MTU/MSS、超时和 DNS 负缓存作为已验证路线之后的诊断分支，并记录测试点和实际端口。

<!-- page -->

## 本地实验：分别检验选路与关联

[Python 选路模型](lab.py) 用两条等长前缀比较 Local Preference、AS_PATH 与限定范围内的 MED。读 [测试](test_lab.py) 后先预测，运行 `python -B -m unittest discover -s . -v`。主路径撤销后选 VPN，恢复后 DX 回来。更具体前缀只覆盖命中的子网。回程缺失与检查点不一致给出两个不同状态。

[Terraform mock](terraform/network.tftest.hcl) 在计划阶段测私有网段，模拟 apply 后测 subnet ID 和 route-table ID 在显式 association 上相符。以下命令仅在离线隔离目录测试，所有运行使用 mock provider。

```text
terraform -chdir=terraform init -backend=false
terraform -chdir=terraform validate
terraform -chdir=terraform test
```

本地模型执行 4 项，未建立 BGP 邻居或发送实际数据包。2 项 Terraform mock 检查用于解释状态关系，未创建 VPC。真实 AWS 只读结果反映默认实际区域中的可见 VPC 与 route table。FRRouting、Direct Connect、ExpressRoute 和云侧切换均为后续现场项目。

<!-- page -->

## English interview practice

1. **Why can a healthy VPN tunnel still drop production TCP?** Tunnel health shows IPsec liveness. Verify BGP prefixes, both route lookups and stateful inspection for the five-tuple.
2. **What is the difference between TGW association and propagation?** Association selects the ingress route table for an attachment. Propagation announces attachment routes to selected tables.
3. **How do you make Direct Connect primary?** Define policy in both directions. Match approved prefixes and lengths, account for attachment-specific priorities and withdraw the primary under observation.
4. **How would you bridge overlapping AWS and Azure ranges?** Prefer staged renumbering. A limited proxy or NAT can bridge selected services with explicit ownership and audit mappings.
5. **DNS works, but the application fails. What evidence matters next?** Record the answer and resolver perspective, then trace both IP directions and the firewall state for the failing connection.
6. **How do you make central inspection resilient?** Preserve state affinity per flow, isolate failure domains, verify both routes and test the actual failover point.

<!-- page -->

## 练习：两张表同时修改就没有对照组

**题 1**　DX 发布 `10.80.0.0/16`，VPN 只发布 `10.80.4.0/24`。向 `10.80.4.17`、`10.80.5.17` 各走哪里？DX 撤销后怎样？

**题 2**　前向查 TGW prod 表得到 Inspection A，返回在 shared 表得到 Inspection B。两处都允许 TCP 443。为什么仍失败？

**题 3**　两端 resolver 都把 `corp.example` 转给对方。AWS 实例间歇故障，为什么检查同名区域和查询源很重要？

**参考答案**

1. 无额外路由时，.4 命中 /24 走 VPN，.5 命中 /16 走 DX。DX 撤销后，只有 .4 仍有路径。要让 VPN 也携带所需 .5 前缀或合适聚合路径，并验证应用。
2. Stateful 检查要求同一流的正反向共享状态。查看真实五元组和节点，再改相应关联表或设备路径。一个安全规则 Allow 无法补回连接状态。
3. 从不同来源查到不同 view 或缓存。验证 suffix 归属、确认匹配哪条规则，再修正转发环路。以相同源和 TTL 条件复测。

<!-- page -->

## 官方资料与验证范围

| 机制 | 官方资料 |
|---|---|
| 前缀、传播与 BGP 偏好 | [AWS TGW](https://docs.aws.amazon.com/vpc/latest/tgw/how-transit-gateways-work.html) · [DX 路由与 communities](https://docs.aws.amazon.com/directconnect/latest/UserGuide/routing-and-bgp.html) · [FRRouting BGP](https://docs.frrouting.org/en/latest/bgp.html) |
| Azure 网络 | [VNet route rules](https://learn.microsoft.com/en-us/azure/virtual-network/virtual-networks-udr-overview) · [ExpressRoute routing](https://learn.microsoft.com/en-us/azure/expressroute/expressroute-optimize-routing) · [Virtual WAN preferences](https://learn.microsoft.com/en-us/azure/virtual-wan/about-virtual-hub-routing-preference) |
| DNS 和 inspection | [Route 53 Resolver](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver.html) · [Azure DNS Private Resolver](https://learn.microsoft.com/en-us/azure/dns/dns-private-resolver-overview) · [AWS Network Firewall](https://docs.aws.amazon.com/network-firewall/latest/developerguide/architectures.html) |
| 配置验证 | [Terraform mock providers](https://developer.hashicorp.com/terraform/language/tests/mocking) · [AWS provider route table association](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/route_table_association) |

文档核对日期 **2026-12-05（NZDT）**。当前选路模型属 `LOCAL_REPRODUCTION_VERIFIED`，关联测试属 `TERRAFORM_MOCK_VERIFIED`，可见网络盘点属 `LIVE_AWS_READ_ONLY_VERIFIED`。拓扑、冗余、DNS 和检查域为 `ARCHITECTURE_DESIGN_ONLY`。真实跨云路径与切换为 `NOT_TESTED`。
