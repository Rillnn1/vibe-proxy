# Vibe Proxy

面向 OpenAI 兼容客户端的多账号反向代理，内置 Web 管理控制台、会话粘性路由与双额度池守护。

## 主要功能

- **OpenAI 兼容接口**：提供 `/v1/models` 与 `/v1/chat/completions`（支持流式 SSE、非流式聚合、工具调用、思考链输出与请求格式清洗）。
- **独立环境**：通过项目级 `pyproject.toml` 与 `.venv` 隔离运行依赖，启动时自动执行兼容性自检。
- **多账号调度**：支持 Vibe OAuth 免回调登录、手动导入上游 Key，提供「粘性优先 / Vibe 余额优先 / 轮询」三种路由策略及失败自动冷却转移。
- **Budget Guard**：定时与请求后自动核查双额度池，发现异常扣费可告警或自动熔断。
- **Web 控制台**：默认路径 `/vibe-panel`，单密码登录（支持 30 天持久化 Cookie、每请求随机 CSP Nonce），提供凭据管理、在线流式调试、请求日志与运行配置。

## 快速开始

需要安装 [`uv`](https://docs.astral.sh/uv/)（Python 3.12+）。

```bash
cd ~/vibe-proxy
uv sync
.venv/bin/python server.py
```

首次启动会自动生成 `config.json`（权限 `0600`），并在日志中打印初始登录密码：

1. 浏览器打开 `http://127.0.0.1:8318/vibe-panel` 登录控制台；
2. 前往「设置与安全」修改初始密码；
3. 在「凭据池」点击 **Vibe OAuth 登录** 或 **导入 Key** 添加账号。

## 后台运行（systemd）

```bash
mkdir -p ~/.config/systemd/user
cp vibe-proxy.service.example ~/.config/systemd/user/vibe-proxy.service
systemctl --user daemon-reload
systemctl --user enable --now vibe-proxy.service
loginctl enable-linger "$USER"
```

## 客户端接入

- **Base URL**：`http://127.0.0.1:8318/v1`
- **API Key**：在后台「概览」或「设置与安全 → Proxy API Keys」按需复制

OpenAI 兼容上游配置示例：

```yaml
openai-compatibility:
  - name: "vibe-proxy"
    base-url: "http://127.0.0.1:8318/v1"
    api-key-entries:
      - api-key: "你的-proxy-api-key"
```

## 注意事项

- 默认仅监听 `127.0.0.1:8318`；如需公网访问，建议前置 HTTPS 反代（Nginx / Caddy / Cloudflare Tunnel），并在 `config.json` 中配置 `trusted_proxies`（经 Cloudflare 时可开启 `trust_cf_header`）。
- 如需升级上游协议依赖，请修改 `pyproject.toml` 版本范围后执行 `uv sync` 并重启验证。
