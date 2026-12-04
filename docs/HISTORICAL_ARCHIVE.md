# 历史工程归档

精简前的 473 个跟踪文件已在 GitHub 按原始 Blob 逐一恢复并校验。

- [带注释标签 `archive/pre-learning-slim-2026-12-05`](https://github.com/miku-wwl/aws-cloudops/tree/archive/pre-learning-slim-2026-12-05)
- [固定源码 `cdcf7377436a5fe06cf89d809887447ac5344665`](https://github.com/miku-wwl/aws-cloudops/tree/cdcf7377436a5fe06cf89d809887447ac5344665)
- [归档 Release 与逐文件 SHA-256 清单](https://github.com/miku-wwl/aws-cloudops/releases/tag/archive/pre-learning-slim-2026-12-05)

## 现行教材与学习入口

- [19 讲 PDF](../textbook/dist/pdf/)与[PDF 合集](<../textbook/dist/AWS-CloudOps-19讲-PDF合集-2026-11.zip>)。

## 历史材料

- [归档完整教材源稿 ZIP](https://github.com/miku-wwl/aws-cloudops/blob/cdcf7377436a5fe06cf89d809887447ac5344665/textbook/dist/AWS-CloudOps-19%E8%AE%B2-%E6%BA%90%E7%A8%BF%E4%B8%8E%E5%AE%9E%E9%AA%8C%E5%B7%A5%E7%A8%8B-2026-11.zip)来自 `cdcf7377436a5fe06cf89d809887447ac5344665`。它包含已归档的实验内容。
- [历史章节实验与原始材料](https://github.com/miku-wwl/aws-cloudops/tree/cdcf7377436a5fe06cf89d809887447ac5344665/textbook/chapters)及[完整出版与验收工具](https://github.com/miku-wwl/aws-cloudops/tree/cdcf7377436a5fe06cf89d809887447ac5344665/textbook/tools)。
- [V1.1 完整记录](https://github.com/miku-wwl/aws-cloudops/blob/cdcf7377436a5fe06cf89d809887447ac5344665/V1.1_PROGRESS.md)及[原版讲义索引](../archive/original-pdfs/README.md)。

在现有仓库中建立单独的历史检出后，可以按原版文档读取源码及实验材料。需要核对原始 Git 字节时，可用文件清单中的 Blob ID 执行 `git cat-file blob <id>`。

```sh
git fetch origin tag archive/pre-learning-slim-2026-12-05
git worktree add --detach ../aws-cloudops-history cdcf7377436a5fe06cf89d809887447ac5344665
```

## 历史离线检查

先在历史检出运行 `python textbook/tools/package.py --verify` 和 `bash textbook/tools/test_all.sh --python`。Terraform 历史测试入口为 `bash textbook/tools/test_all.sh --terraform`，使用 mock providers。
V1.1 为 **PAUSED**。第 02 讲留有已完成的真实 AWS 故障注入、恢复和清理证据。第 03 讲的 V1.1 现场实验已取消。

本轮状态为 `HISTORICAL_EVIDENCE_PRESERVED` 和 `HISTORICAL_EXPERIMENTS_NOT_RERUN`。已归档的历史安全发现以原报告为准。
