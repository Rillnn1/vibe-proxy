# Vibe Proxy

<p>
  <img alt="Python 3.12+" src="https://img.shields.io/badge/Python-3.12%2B-3776AB?style=flat-square&logo=python&logoColor=white">
  <img alt="uv" src="https://img.shields.io/badge/Managed%20by-uv-DE5FE9?style=flat-square">
  <img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-2EA043?style=flat-square">
</p>

面向 OpenAI 兼容客户端的多账号反向代理服务，内置单文件 Web 管理控制台、会话粘性路由、双额度池守护（Budget Guard）与完善的请求清洗能力。

---

## 核心特性

### 1. OpenAI 兼容协议层
- 提供标准 `GET /v1/models`、`POST /v1/chat/completions` 与 `GET /health` 健康检查接口。
- **全形态响应兼容**：支持原生流式 SSE、非流式请求自动上游流式聚合，并将结构化思考链块统一展平为 `content` + `reasoning_content`。
- **深度请求清洗**：按字段白名单过滤非兼容参数（如 `stream_options`、`cache_control`、`developer` 角色转换等），自动将第三方 `tool_call_id` 确定性归一化为上游兼容格式，并剥离客户端敏感请求头。

### 2. 多账号调度与容灾
- **多种接入方式**：支持后台免回调端口的 **Vibe OAuth 登录**、**OIDC 账号登录（自动刷新令牌）** 以及 **手动导入上游 Key**。
- **三种路由策略**：
  - `sticky_priority`（默认）：基于会话哈希的粘性路由 + 优先级，最大化上游提示词缓存命中率；
  - `most_vibe_budget`：按剩余 Vibe 额度优先调度；
  - `round_robin`：同优先级账号均匀轮询。
- **自动故障转移**：遇到 401/402/403/429/5xx 或网络异常自动标记冷却（遵循 `Retry-After`）并无缝切换备用账号；OIDC 401 自动强制刷新重试。

### 3. 双额度池守护（Budget Guard）
- 定期与请求后自动核查账号双额度池使用率，实时展示剩余额度与重置时间。
- 检测到非预期额度池异常增长时立即记录告警，并可自动熔断暂停该账号路由止损（支持后台人工核验后一键解除）。
- 默认在 Vibe 月度额度耗尽（≥ 99.9%）时停止调度，防止无意触发超额计费（可在后台按需开启 `allow_payg_overage`）。

### 4. 内置 Web 管理控制台
- 默认入口 `/vibe-panel`（可自定义路径），零前端构建依赖，单文件托管。
- 提供 **概览仪表盘**、**凭据池管理**、**在线流式对话调试**、**实时请求日志（含 TTFT / Token / 缓存命中统计）** 与 **运行配置与密钥管理**。
- 开箱即用的安全加固：PBKDF2-SHA256 密码哈希、HMAC 持久化会话（支持 30 天免登录与全设备一键吊销）、每请求随机 CSP Nonce、CSRF 来源校验、登录失败 IP 锁定、凭据文件 `0600` 原子落盘。

---

## 工作流程

```text
OpenAI 兼容客户端（编程 Agent / 聊天客户端 / SDK）
          │  Authorization: Bearer sk-vibe-...
          ▼
┌───────────────────────────────────────────────────┐
│                Vibe Proxy (:8318)                 │
│  • 代理 Key 鉴权 & 请求体限流                      │
│  • 请求头剥离 & Payload 清洗 & 会话 ID 派生         │
│  • 粘性 / 余额 / 轮询调度 & 故障冷却转移            │
│  • Budget Guard 双额度池巡检与熔断                 │
│  • Web 控制台 (/vibe-panel)                       │
└─────────────────────────┬─────────────────────────┘
                          │  多账号凭据池 (auths/*.json)
                          ▼
                   上游 Vibe API 端点
```

---

## 快速开始

### 环境要求
- Python **3.12+**
- [`uv`](https://docs.astral.sh/uv/) 包管理器

### 安装与启动

```bash
git clone https://github.com/Rillnn1/vibe-proxy.git
cd vibe-proxy
uv sync
.venv/bin/python server.py
```

首次启动会自动完成以下初始化：
1. 在项目目录创建 `config.json`（权限 `0600`）与 `auths/`（权限 `0700`）；
2. 自动生成一组随机 Proxy API Key 与管理员初始密码，并在终端日志中打印：
   ```text
   [INIT] Generated initial admin password for 'admin': <初始密码>
   ```
3. 浏览器打开 `http://127.0.0.1:8318/vibe-panel` 登录控制台：
   - 前往 **设置与安全** 修改默认管理员密码；
   - 前往 **凭据池** 点击 **Vibe OAuth 登录** 或 **导入 Key** 添加至少一个上游账号；
   - 前往 **在线测试** 验证对话与流式输出正常。

---

## 接口一览

| 路径 | 方法 | 鉴权方式 | 说明 |
| --- | --- | --- | --- |
| `/health` | `GET` | 公开 | 服务健康检查，返回 `{"status":"ok"}` |
| `/v1/models` | `GET` | Proxy API Key | 拉取并缓存可用模型列表 |
| `/v1/chat/completions` | `POST` | Proxy API Key | OpenAI 兼容对话补全（流式 / 非流式 / 工具调用 / 思考链） |
| `/vibe-panel` | `GET` | 管理员登录态 | Web 管理控制台（路径可通过 `admin_path` 自定义） |

---

## 客户端接入示例

- **Base URL**：`http://127.0.0.1:8318/v1`
- **API Key**：在管理台「概览」或「设置与安全 → Proxy API Keys」按需查看/复制（支持多 Key 管理与自定义 Key）

### 1. `curl` 测试

```bash
curl http://127.0.0.1:8318/v1/chat/completions \
  -H "Authorization: Bearer 你的-proxy-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "你的可用模型ID",
    "stream": true,
    "messages": [
      {"role": "user", "content": "你好，请简短自我介绍"}
    ]
  }'
```

### 2. OpenAI Python SDK

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://127.0.0.1:8318/v1",
    api_key="你的-proxy-api-key",
)

resp = client.chat.completions.create(
    model="你的可用模型ID",
    messages=[{"role": "user", "content": "Hello!"}],
)
print(resp.choices[0].message.content)
```

### 3. 通用 OpenAI 兼容客户端（YAML 示例）

```yaml
openai-compatibility:
  - name: "vibe-proxy"
    base-url: "http://127.0.0.1:8318/v1"
    api-key-entries:
      - api-key: "你的-proxy-api-key"
```

---

## 生产部署

### 1. 使用 `systemd` 后台常驻（Linux）

项目根目录已提供服务模板 [vibe-proxy.service.example](vibe-proxy.service.example)（默认假设代码位于 `~/vibe-proxy`）：

```bash
mkdir -p ~/.config/systemd/user
cp vibe-proxy.service.example ~/.config/systemd/user/vibe-proxy.service
systemctl --user daemon-reload
systemctl --user enable --now vibe-proxy.service
loginctl enable-linger "$USER"
```

常用运维命令：

```bash
systemctl --user status vibe-proxy.service
journalctl --user -u vibe-proxy.service -f
```

### 2. 反向代理与公网访问（HTTPS）

服务默认仅绑定 `127.0.0.1:8318`。如需公网访问，**强烈建议**前置 Nginx / Caddy / Cloudflare Tunnel 启用 HTTPS，并注意为流式 SSE 关闭响应缓冲。

**Nginx 关键配置片段：**

```nginx
location / {
    proxy_pass http://127.0.0.1:8318;
    proxy_http_version 1.1;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;

    # 流式 SSE 必须关闭缓冲，避免长时间等待或卡顿
    proxy_buffering off;
    proxy_cache off;
    proxy_read_timeout 600s;
}
```

**Caddy 示例：**

```caddy
your-domain.example.com {
    reverse_proxy 127.0.0.1:8318 {
        flush_interval -1
    }
}
```

> 若前置反代部署在本机之外，请在 `config.json` 的 `trusted_proxies` 中填写反代来源 IP/CIDR；若经 Cloudflare Tunnel / Proxy 接入，可按需开启 `trust_cf_header: true` 以正确识别客户端真实 IP。

---

## 配置参考（`config.json`）

完整字段示例见 [config.example.json](config.example.json)，常用配置如下（大部分运行参数可直接在 Web 控制台实时修改）：

| 配置项 | 默认值 | 说明 |
| --- | --- | --- |
| `host` / `port` | `127.0.0.1` / `8318` | 监听地址与端口 |
| `admin_path` | `/vibe-panel` | Web 控制台访问路径（修改后需重启生效） |
| `proxy_api_keys` | 自动生成 | 客户端调用 `/v1/*` 使用的 Bearer Key 列表 |
| `routing_strategy` | `sticky_priority` | 路由策略：`sticky_priority` / `most_vibe_budget` / `round_robin` |
| `budget_guard_enabled` | `true` | 是否开启双额度池巡检与异常检测 |
| `budget_guard_auto_pause` | `true` | 检测到异常扣费时是否自动熔断暂停该账号 |
| `allow_payg_overage` | `false` | 月度池耗尽后是否允许按量计费账号继续路由 |
| `budget_poll_interval_s` | `180` | 后台额度巡检间隔（秒，范围 `30–3600`） |
| `model_catalog_ttl_s` | `600` | 模型目录缓存有效期（秒，范围 `60–86400`） |
| `max_request_body_mb` | `16` | 单次请求体大小上限（MB，范围 `1–128`） |
| `request_timeout_s` | `300.0` | 上游请求超时时间（秒） |
| `trusted_proxies` | `["127.0.0.1", "::1"]` | 信任的反向代理 IP/CIDR 列表（用于识别真实 IP 与防爆破限流） |
| `trust_cf_header` | `false` | 是否信任 `CF-Connecting-IP` 请求头（仅经 Cloudflare 时开启） |

---

## 安全建议

- **切勿提交敏感文件**：`.gitignore` 已默认忽略 `config.json`、`auths/*.json` 与 `.revoked_sessions.json`，打包或备份时请同样注意隔离。
- **及时修改初始密码**：首次登录后请立刻在后台修改默认密码，并按需自定义 `admin_path`。
- **升级上游依赖**：如需更新协议依赖版本，修改 `pyproject.toml` 中的版本范围后执行 `uv sync` 并重启服务，启动时会自动运行兼容性自检。

---

## 免责声明

本项目仅供个人学习、协议研究与自建反向代理工具使用。请遵守相关上游服务的用户协议与使用规范，因不当使用或违规分发所产生的一切后果由使用者自行承担。

## 开源协议

本项目基于 [MIT License](LICENSE) 开源。
