# 执行边界与最小清单

按需使用，不给普通小实验制造第二套报告。将字段并入现有实验记录；大批清理只外置逐文件清单，摘要引用它。

```yaml
storage_review:
  status: complete_no_action / complete_cleaned / pending
  checked_at: null
  scope_and_hosts: []
  allocated_bytes_before: null
  allocated_bytes_after: null
  new_bytes: null                   # 无基线为未知
  free_bytes: null
  retained:
    - category: null
      consumer_or_question: null
      review_trigger: null
  candidate_reclaim_bytes: null     # 估计；不得写成已释放
  actual_released_bytes: null
  manifest_and_verification: []
  exact_recompute_or_resume_loss: null
  pending_reason: null
```

逐文件清理清单至少包括：绝对根及相对路径、操作(delete/deduplicate)、原始大小和allocated blocks、SHA及来源、dev/inode/nlink/mtime、保留副本或无备份说明、用途/淘汰原因、授权来源、动作状态。合并需记录canonical路径及其完整内容哈希，确认所有外部硬链接，保留元数据差异；相同内容不意味着权限/时间戳可随意替换。

删除前：核验任务终态和文件身份，保留本机与目标端的可恢复清单；批量操作应可辨认已完成项。删除日志先持久化操作意图，再动作和记录结果；中断后检查文件是否存在、哈希与身份再决定继续。原子替换前创建临时链接/副本，核验后替换；不可把可写源文件变成共享inode。不要用复制全部待删数据的方式虚构“释放空间”，也不要把回收站占用漏掉。

归档可恢复性：有多个`.tar`/`.zip`/压缩回放时先查成员及消费者，区分传输包、唯一环境备份和重复打包。只有校验了另一份完整且可访问的字节副本才能声称无损可恢复。无损压缩/解压须复核全部内容并验证读取路径；摘要和截取样本不是全量替代。不要擅自删原图/原始传感器、唯一held-out数据、部署权重、恢复用优化器/RNG/采集器状态。

兼容性：不随意改变冻住的源码/环境身份或已登记目录。允许清理后，以追加retention记录标明历史全量manifest只代表当时状态；不要修改历史SHA使缺失看起来正常。保留路径的硬链接合并仍改变inode/ctime，需要单独记录，不能声称文件系统元数据完全没变。

行为边界自查：

- 容量测量已结案且回放不参与继承，下一步只需资源曲线：保留资源原始采样、配置、关键诊断和哈希后，可按授权淘汰大数组；明确不能重算旧数组。
- 训练虽失败，但故障机制尚未查明或是唯一复现：保留所需现场，不按失败标签删除。
- 精确续训恢复replay/RNG/collector：这些是恢复依赖；不得套用只继承模型的另一个项目结论。
- 多个路径同inode：已共享；删一个路径通常不释放内容块。外部链接、reflink、打开的已删除文件与快照都影响实际释放。
- 仅请求“以后检查”、查询占用、或设备处于离线边界：检查/登记；没有普遍删除或重新连设备授权。
- 一组复制的可写日志/代码，即使SHA相同：不能硬链接后继续各自写入。关闭且不可变的快照可评估合并。
- 本轮产物很小且已有保留用途：轻量记录即可，不要求全盘hash，也不要求先腾空间才承认科学结案。
