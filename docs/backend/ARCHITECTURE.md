# 后端架构设计说明

## 最小版本的分层

```
HTTP 请求
  ↓
main.py        FastAPI 路由、CORS、错误映射
  ↓
service.py     业务编排
  ↓
agent.py       AgentScope 智能体、消息转换、回复提取
  ↓
config.py      环境变量与模型配置
```

`schemas.py` 定义各层共用的请求/响应模型，保证前后端字段一致。

## 关键决策

### 1. 后端无状态

前端维护对话历史，每次请求通过 `history` 传回；后端每次请求新建一个 Agent 实例。

收益：

- 实现最简单；
- 多用户之间不会串上下文；
- 服务可以随时水平扩展；
- 不需要在服务端做会话存储和过期清理。

代价：

- 每次请求都要重新构造 Agent；
- 对话历史完全由前端控制，后续如果要做服务端会话持久化，需要改接口契约。

### 2. 模型配置外置

模型名、base URL 和 API Key 通过环境变量读取，密钥放在 `backend/.env`，该文件被 `.gitignore` 忽略。

收益：换模型或换环境不需要改代码，也不会把密钥提交到 Git。

### 3. 使用 AgentScope 原生对象

后端使用 AgentScope 2.0.12 的：

- `OpenAICredential`
- `OpenAIChatModel`
- `OpenAIChatFormatter`
- `Agent`
- `Msg` / `TextBlock`

没有自己手写 OpenAI HTTP 请求，后续要加工具、ReAct、结构化输出时可以直接沿用框架能力。

## 后续扩展方向

- 增加工具（Toolkit）和 ReAct 多轮调用；
- 服务端会话持久化，前端只传 `session_id`；
- 流式输出（SSE）；
- 动态风险评估与人工接管机制，对应第 1 章思考题 7 和 9。
