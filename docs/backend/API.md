# 后端接口文档（AgentScope 最小智能体）

后端服务地址：`http://127.0.0.1:8000`

## `GET /api/health`

健康检查。

响应：

```json
{
  "status": "ok"
}
```

## `POST /api/chat`

发送消息并获取智能体回复。

请求头：

```http
Content-Type: application/json
```

请求体：

```json
{
  "message": "你好",
  "history": [
    { "role": "user", "content": "上一轮的问题" },
    { "role": "assistant", "content": "上一轮的回答" }
  ]
}
```

字段说明：

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `message` | string | 是 | 本轮用户消息，不能为空 |
| `history` | array | 否 | 历史消息，默认空数组 |
| `history[].role` | string | 是 | 只能是 `user` 或 `assistant` |
| `history[].content` | string | 是 | 历史消息内容，不能为空 |

响应体：

```json
{
  "reply": "你好！我是智能助手。"
}
```

字段说明：

| 字段 | 类型 | 说明 |
|---|---|---|
| `reply` | string | 智能体的本轮回复文本 |

错误响应（HTTP 500）：

```json
{
  "detail": "Agent error: ..."
}
```

## 接口约定

- 前端负责维护会话历史，并在每次请求中通过 `history` 传给后端。
- 后端保持无状态，每次请求新建一个 Agent 实例，避免多用户之间的上下文串扰。
- `history` 的顺序必须是时间从早到晚。
- 最小版本不实现流式输出、工具调用和持久化存储。
