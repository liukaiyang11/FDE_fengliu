# 任务状态、动作账本与补偿矩阵（空白模板）

客户/项目/流程版本：
权威业务系统及记录标识：
运行存储与恢复目标：

## 状态及迁移

| 当前状态 | 事件/条件 | 校验规则 | 下一状态 | 证据/记录 |
|---|---|---|---|---|
| CREATED | | | | |
| RUNNING | | | | |
| WAITING_APPROVAL | | | | |
| WAITING_RETRY | | | | |
| RECONCILING | | | | |
| COMPENSATING | | | | |
| MANUAL_REVIEW | | | | |
| TERMINAL | | | | |

## 动作账本（设计字段）

task_id / tenant_id / action_id / idempotency_key / payload_digest / target / status / business_id / attempt / error_code / observed_at / confirmed_at / evidence_ref

| 动作 | 风险级别 | 幂等/唯一性证据 | 未知结果查询 | 可补偿动作 | 禁止自动处理边界 |
|---|---|---|---|---|---|
| | | | | | |

## 待审批事件

审批 ID、获批内容摘要、审批人/角色、有效期、事件 ID、验签/身份认证、去重、版本检查、恢复前的最新权限及业务状态核验。

## 事故恢复

- [ ] 已冻结新的风险动作
- [ ] 已核对账本与权威系统
- [ ] 已确定受影响业务对象
- [ ] 已记录继续、补偿或人工决定
- [ ] 恢复条件得到授权
