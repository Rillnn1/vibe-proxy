from __future__ import annotations

import hashlib
import json
import re
import string
import time
import uuid
from typing import Any

from vibe import __version__ as VIBE_VERSION
from vibe.core.telemetry.build_metadata import build_launch_context, build_request_metadata
from vibe.utils.http import get_user_agent
from vibe.utils.terminal import TerminalEmulator

VIBE_USER_AGENT = get_user_agent("mistral")
_ALNUM = string.ascii_letters + string.digits
_UPSTREAM_TC_ID_RE = re.compile(r"^[A-Za-z0-9]{9}$")

UPSTREAM_ALLOWED_FIELDS = frozenset({
    "model",
    "messages",
    "temperature",
    "top_p",
    "max_tokens",
    "stream",
    "stop",
    "random_seed",
    "metadata",
    "response_format",
    "tools",
    "tool_choice",
    "presence_penalty",
    "frequency_penalty",
    "min_tokens",
    "repetition_penalty",
    "top_k",
    "logprobs",
    "top_logprobs",
    "n",
    "prediction",
    "parallel_tool_calls",
    "reasoning_effort",
    "prompt_mode",
    "guardrails",
    "prompt_cache_key",
    "safe_prompt",
})

VALID_REASONING_EFFORTS = frozenset({"none", "low", "medium", "high", "max"})


class UpstreamStreamError(Exception):
    """Raised when an upstream SSE stream yields no valid chunks or an in-band error object."""


def normalize_tool_call_id(raw_id: Any) -> str:
    """Ensure tool_call_id conforms to upstream 9-char alphanumeric format deterministically."""
    s = str(raw_id or "").strip()
    if _UPSTREAM_TC_ID_RE.match(s):
        return s
    digest = hashlib.sha256(s.encode("utf-8")).digest()
    val = int.from_bytes(digest[:8], "big")
    chars = []
    base = len(_ALNUM)
    for _ in range(9):
        chars.append(_ALNUM[val % base])
        val //= base
    return "".join(chars)


def derive_session_id(
    payload: dict[str, Any],
    incoming_headers: dict[str, str],
    resolved_model: str,
    tenant_id: str = "",
) -> str:
    """Derive a stable UUID session_id / x-affinity isolated per caller tenant (proxy key)."""
    t_prefix = f"t:{tenant_id}:" if tenant_id else ""
    for key in ("x-session-id", "x-affinity", "x-conversation-id"):
        val = (incoming_headers.get(key) or "").strip()
        if val:
            return str(uuid.uuid5(uuid.NAMESPACE_URL, f"vibe-hdr:{t_prefix}{val}"))

    cache_key = payload.get("prompt_cache_key")
    if isinstance(cache_key, str) and cache_key.strip():
        return str(uuid.uuid5(uuid.NAMESPACE_URL, f"vibe-key:{t_prefix}{cache_key.strip()}"))

    messages = payload.get("messages")
    if isinstance(messages, list) and messages:
        seed_parts: list[str] = [f"{t_prefix}{resolved_model}"]
        got_sys = False
        got_user = False
        for m in messages:
            if not isinstance(m, dict):
                continue
            role = m.get("role", "")
            if role in ("system", "developer") and not got_sys:
                c = m.get("content", "")
                seed_parts.append("sys:" + (c[:1024] if isinstance(c, str) else json.dumps(c, ensure_ascii=False)[:1024]))
                got_sys = True
            elif role == "user":
                c = m.get("content", "")
                seed_parts.append("usr:" + (c[:1024] if isinstance(c, str) else json.dumps(c, ensure_ascii=False)[:1024]))
                got_user = True
                # Stop at the first user turn so later mid-conversation system injections never shift session_id
                break
        if len(seed_parts) > 1:
            digest = hashlib.sha256("\n".join(seed_parts).encode("utf-8")).hexdigest()
            return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"vibe-conv:{digest[:32]}"))

    return str(uuid.uuid4())


def derive_turn_message_id(session_id: str, messages: Any) -> str:
    """Derive per-turn `user-turn-<32hex>-<turn_idx>` message_id without redundant serialization."""
    user_count = 0
    last_user_msg: dict[str, Any] | None = None
    if isinstance(messages, list):
        for m in messages:
            if isinstance(m, dict) and m.get("role") == "user":
                user_count += 1
                last_user_msg = m
    turn_idx = max(1, user_count)
    last_user_raw = ""
    if last_user_msg is not None:
        c = last_user_msg.get("content", "")
        if isinstance(c, str):
            last_user_raw = c[:512]
        else:
            last_user_raw = json.dumps(c, ensure_ascii=False)[:512]
    h = hashlib.sha256(f"{session_id}:{turn_idx}:{last_user_raw}".encode("utf-8")).hexdigest()[:32]
    return f"user-turn-{h}-{turn_idx}"


def infer_call_type(messages: Any) -> str:
    """Use main_call on fresh user turn and secondary_call on tool follow-up iterations."""
    if not isinstance(messages, list) or not messages:
        return "main_call"
    for m in reversed(messages):
        if isinstance(m, dict) and m.get("role"):
            return "secondary_call" if str(m.get("role")) == "tool" else "main_call"
    return "main_call"


def build_vibe_metadata(
    *,
    session_id: str,
    call_type: str = "main_call",
    message_id: str,
) -> dict[str, str]:
    launch = build_launch_context(
        agent_entrypoint="cli",
        agent_version=VIBE_VERSION,
        client_name="vibe-cli",
        client_version=VIBE_VERSION,
        terminal_emulator=TerminalEmulator.UNKNOWN,
    )
    meta = build_request_metadata(
        launch_context=launch,
        session_id=session_id,
        call_type=call_type if call_type in ("main_call", "secondary_call") else "main_call",
        message_id=message_id,
    )
    return {k: str(v) for k, v in meta.model_dump(exclude_none=True).items()}


def verify_vibe_compat() -> dict[str, Any]:
    """Fail-fast startup smoke check for vibe protocol runtime APIs."""
    try:
        meta = build_vibe_metadata(
            session_id="00000000-0000-0000-0000-000000000000",
            call_type="main_call",
            message_id="user-turn-00000000000000000000000000000000-1",
        )
        if not isinstance(meta, dict) or not meta.get("call_source") or len(meta) < 8:
            raise ValueError(f"Unexpected telemetry metadata structure: keys={sorted(meta.keys()) if isinstance(meta, dict) else type(meta)}")
        if not isinstance(VIBE_USER_AGENT, str) or VIBE_VERSION not in VIBE_USER_AGENT:
            raise ValueError(f"Unexpected User-Agent format: {VIBE_USER_AGENT!r}")

        from vibe.setup.auth.browser_sign_in import BrowserSignInService
        from vibe.setup.auth.http_browser_sign_in_gateway import HttpBrowserSignInGateway

        for attr in ("start_attempt", "complete_attempt", "aclose"):
            if not callable(getattr(BrowserSignInService, attr, None)):
                raise AttributeError(f"BrowserSignInService.{attr} missing")
        if not callable(HttpBrowserSignInGateway):
            raise TypeError("HttpBrowserSignInGateway is not callable")
        return {
            "vibe_version": VIBE_VERSION,
            "user_agent": VIBE_USER_AGENT,
            "metadata_fields": len(meta),
            "call_source": meta.get("call_source", ""),
        }
    except Exception as exc:
        raise RuntimeError(
            f"Incompatible vibe runtime version ({VIBE_VERSION}): {exc}. "
            "Pin a verified version in pyproject.toml or update vibe_protocol.py / auth_store.py."
        ) from exc


_UPSTREAM_PASSTHROUGH_PART_TYPES = frozenset({
    "thinking",
    "document_url",
    "input_audio",
    "reference",
    "file",
    "resource",
    "resource_link",
    "tool_reference",
})


def _is_number(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _is_int(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _sanitize_content_part(part: Any) -> dict[str, Any] | None:
    if not isinstance(part, dict):
        return None
    ptype = part.get("type")
    if ptype in ("text", "input_text"):
        txt = part.get("text")
        return {"type": "text", "text": str(txt) if txt is not None else ""}
    if ptype in ("image_url", "input_image"):
        img = part.get("image_url")
        if isinstance(img, str) and img.strip():
            return {"type": "image_url", "image_url": img.strip()}
        if isinstance(img, dict) and img.get("url"):
            cleaned_img: dict[str, Any] = {"url": str(img["url"])}
            if isinstance(img.get("detail"), str) and img["detail"]:
                cleaned_img["detail"] = img["detail"]
            return {"type": "image_url", "image_url": cleaned_img}
        return None
    if ptype in _UPSTREAM_PASSTHROUGH_PART_TYPES:
        cleaned = {k: v for k, v in part.items() if k not in ("cache_control",) and v is not None}
        return cleaned
    return None


def _sanitize_content(content: Any, *, allow_none: bool = False) -> Any:
    if content is None:
        return None if allow_none else ""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = [p for raw in content if (p := _sanitize_content_part(raw)) is not None]
        if not parts:
            return None if allow_none else ""
        return parts
    return json.dumps(content, ensure_ascii=False)


def _sanitize_tools(raw_tools: Any) -> list[dict[str, Any]]:
    if not isinstance(raw_tools, list):
        return []
    out_tools: list[dict[str, Any]] = []
    for item in raw_tools:
        if not isinstance(item, dict):
            continue
        ttype = item.get("type")
        if ttype not in (None, "function"):
            # Drop OpenAI-only built-in tools (e.g. web_search, file_search, code_interpreter)
            continue
        fn = item.get("function")
        if not isinstance(fn, dict):
            continue
        name = str(fn.get("name") or "").strip()
        if not name:
            continue
        clean_fn: dict[str, Any] = {"name": name}
        if isinstance(fn.get("description"), str):
            clean_fn["description"] = fn["description"]
        if isinstance(fn.get("parameters"), dict):
            clean_fn["parameters"] = fn["parameters"]
        if isinstance(fn.get("strict"), bool):
            clean_fn["strict"] = fn["strict"]
        out_tools.append({"type": "function", "function": clean_fn})
    return out_tools


def _sanitize_tool_choice(raw_tc: Any) -> Any:
    if isinstance(raw_tc, str):
        val = raw_tc.strip().lower()
        if val == "required":
            return "any"
        if val in ("auto", "none", "any"):
            return val
        return None
    if isinstance(raw_tc, dict):
        fn = raw_tc.get("function")
        if isinstance(fn, dict) and isinstance(fn.get("name"), str) and fn["name"].strip():
            return {"type": "function", "function": {"name": fn["name"].strip()}}
    return None


def _sanitize_response_format(raw_rf: Any) -> dict[str, Any] | None:
    if not isinstance(raw_rf, dict):
        return None
    rf_type = str(raw_rf.get("type") or "").strip()
    if rf_type in ("text", "json_object"):
        return {"type": rf_type}
    if rf_type == "json_schema" and isinstance(raw_rf.get("json_schema"), dict):
        js = raw_rf["json_schema"]
        clean_js = {k: v for k, v in js.items() if k in ("name", "description", "schema", "strict") and v is not None}
        if clean_js.get("name") or clean_js.get("schema"):
            return {"type": "json_schema", "json_schema": clean_js}
    return None


def _normalize_messages(raw_messages: list[Any]) -> list[dict[str, Any]]:
    tc_name_by_id: dict[str, str] = {}
    out_msgs: list[dict[str, Any]] = []
    pending_tc_ids: list[str] = []
    deferred_system_msgs: list[dict[str, Any]] = []

    def _flush_deferred_systems() -> None:
        if deferred_system_msgs:
            out_msgs.extend(deferred_system_msgs)
            deferred_system_msgs.clear()

    def _flush_missing_tool_responses() -> None:
        if pending_tc_ids:
            for missing_id in list(pending_tc_ids):
                out_msgs.append({
                    "role": "tool",
                    "tool_call_id": missing_id,
                    "name": tc_name_by_id.get(missing_id, "tool"),
                    "content": "[No tool output recorded]",
                })
            pending_tc_ids.clear()
        _flush_deferred_systems()

    for item in raw_messages:
        if not isinstance(item, dict):
            continue
        role = str(item.get("role") or "").strip().lower()
        if role == "developer":
            role = "system"
        if role not in ("system", "user", "assistant", "tool"):
            continue

        if role == "system":
            sys_msg = {
                "role": "system",
                "content": _sanitize_content(item.get("content"), allow_none=False),
            }
            if pending_tc_ids:
                # Defer mid-tool-sequence system reminders until tool results finish so real tool outputs aren't dropped
                deferred_system_msgs.append(sys_msg)
            else:
                out_msgs.append(sys_msg)
            continue

        if role != "tool" and (pending_tc_ids or deferred_system_msgs):
            _flush_missing_tool_responses()

        if role == "user":
            out_msgs.append({
                "role": "user",
                "content": _sanitize_content(item.get("content"), allow_none=False),
            })
            continue

        if role == "assistant":
            out: dict[str, Any] = {
                "role": "assistant",
                "prefix": bool(item["prefix"]) if isinstance(item.get("prefix"), bool) else False,
            }
            content = _sanitize_content(item.get("content"), allow_none=True)
            reasoning = item.get("reasoning_content")
            if not isinstance(reasoning, str) or not reasoning.strip():
                alt_reasoning = item.get("reasoning")
                if isinstance(alt_reasoning, str) and alt_reasoning.strip():
                    reasoning = alt_reasoning

            if isinstance(reasoning, str) and reasoning.strip():
                thinking_block = {"type": "thinking", "thinking": [{"type": "text", "text": reasoning}]}
                if isinstance(content, str):
                    content = [thinking_block, *([{"type": "text", "text": content}] if content else [])]
                elif content is None:
                    content = [thinking_block]
                elif isinstance(content, list):
                    has_thinking = any(isinstance(p, dict) and p.get("type") == "thinking" for p in content)
                    if not has_thinking:
                        content = [thinking_block, *content]

            norm_tcs: list[dict[str, Any]] = []
            if isinstance(item.get("tool_calls"), list):
                for idx, tc in enumerate(item["tool_calls"]):
                    if not isinstance(tc, dict):
                        continue
                    fn = tc.get("function")
                    if not isinstance(fn, dict):
                        continue
                    fn_name = str(fn.get("name") or "").strip()
                    if not fn_name:
                        continue
                    norm_id = normalize_tool_call_id(tc.get("id") or f"tc-{len(out_msgs)}-{idx}")
                    args_val = fn.get("arguments")
                    args_str = args_val if isinstance(args_val, str) else json.dumps(args_val if args_val is not None else {}, ensure_ascii=False)
                    tc_idx = tc["index"] if _is_int(tc.get("index")) else idx
                    norm_tcs.append({
                        "id": norm_id,
                        "type": "function",
                        "index": tc_idx,
                        "function": {"name": fn_name, "arguments": args_str},
                    })
                    tc_name_by_id[norm_id] = fn_name

            if norm_tcs:
                out["tool_calls"] = norm_tcs
                out["content"] = content if content is not None else ""
                pending_tc_ids = [tc["id"] for tc in norm_tcs]
            else:
                out["content"] = content if content is not None else ""

            out_msgs.append(out)
            continue

        if role == "tool":
            raw_tc_id = item.get("tool_call_id")
            if raw_tc_id is None:
                continue
            norm_id = normalize_tool_call_id(raw_tc_id)
            if norm_id not in pending_tc_ids:
                # Drop orphaned/duplicate tool results that lack a preceding assistant.tool_calls match
                continue
            pending_tc_ids.remove(norm_id)
            tool_msg: dict[str, Any] = {
                "role": "tool",
                "tool_call_id": norm_id,
                "content": _sanitize_content(item.get("content"), allow_none=False),
            }
            tool_name = str(item.get("name") or "").strip() or tc_name_by_id.get(norm_id, "")
            if tool_name:
                tool_msg["name"] = tool_name
            out_msgs.append(tool_msg)
            if not pending_tc_ids:
                _flush_deferred_systems()

    if pending_tc_ids or deferred_system_msgs:
        _flush_missing_tool_responses()

    # Upstream rejects trailing assistant messages unless prefix=True (or drop empty trailing assistant placeholders)
    while out_msgs and out_msgs[-1].get("role") == "assistant" and not out_msgs[-1].get("tool_calls"):
        last_c = out_msgs[-1].get("content")
        if last_c == "" or last_c is None or last_c == []:
            if len(out_msgs) > 1:
                out_msgs.pop()
                continue
        else:
            out_msgs[-1]["prefix"] = True
        break

    return out_msgs


def prepare_vibe_request(
    openai_payload: dict[str, Any],
    incoming_headers: dict[str, str],
    *,
    model_aliases: dict[str, str] | None = None,
    force_upstream_stream: bool = True,
    tenant_id: str = "",
) -> tuple[dict[str, Any], dict[str, str], str]:
    """Convert an OpenAI chat completion request into an upstream Vibe wire request."""
    src = dict(openai_payload)
    out: dict[str, Any] = {}

    model = str(src.get("model") or "").strip()
    if not model:
        raise ValueError("'model' must be a non-empty string")
    if model_aliases and model in model_aliases:
        model = model_aliases[model]
    out["model"] = model

    if src.get("max_tokens") is None and src.get("max_completion_tokens") is not None:
        out["max_tokens"] = src["max_completion_tokens"]

    if src.get("random_seed") is None and isinstance(src.get("seed"), int) and not isinstance(src.get("seed"), bool):
        out["random_seed"] = src["seed"]

    re_val = src.get("reasoning_effort")
    if isinstance(re_val, str):
        re_low = re_val.strip().lower()
        if re_low == "minimal":
            re_low = "low"
        elif re_low == "xhigh":
            re_low = "high"
        if re_low in VALID_REASONING_EFFORTS:
            out["reasoning_effort"] = re_low

    for k, v in src.items():
        if k in UPSTREAM_ALLOWED_FIELDS and k not in ("model", "reasoning_effort", "metadata", "tools", "tool_choice", "response_format") and v is not None:
            out[k] = v

    # Sanitize tools / tool_choice / response_format
    clean_tools = _sanitize_tools(src.get("tools"))
    if clean_tools:
        out["tools"] = clean_tools
        if "tool_choice" in src and src["tool_choice"] is not None:
            clean_tc = _sanitize_tool_choice(src["tool_choice"])
            if clean_tc is not None:
                out["tool_choice"] = clean_tc
        if "parallel_tool_calls" not in out:
            out["parallel_tool_calls"] = True
    else:
        out.pop("tools", None)
        out.pop("tool_choice", None)
        out.pop("parallel_tool_calls", None)

    if "response_format" in src and src["response_format"] is not None:
        clean_rf = _sanitize_response_format(src["response_format"])
        if clean_rf is not None:
            out["response_format"] = clean_rf

    # Sanitize numeric bounds & conflicting parameters (preserve upstream model defaults when omitted)
    if "temperature" in out:
        if _is_number(out["temperature"]):
            out["temperature"] = min(max(float(out["temperature"]), 0.0), 1.5)
        else:
            out.pop("temperature", None)

    if "top_p" in out:
        if _is_number(out["top_p"]):
            tp = float(out["top_p"])
            out["top_p"] = min(max(tp, 1e-4), 1.0)
        else:
            out.pop("top_p", None)

    if "max_tokens" in out:
        if not (_is_int(out["max_tokens"]) and out["max_tokens"] > 0):
            out.pop("max_tokens", None)

    if "min_tokens" in out:
        if not (_is_int(out["min_tokens"]) and out["min_tokens"] >= 0):
            out.pop("min_tokens", None)

    if "n" in out:
        if not (_is_int(out["n"]) and out["n"] >= 1):
            out.pop("n", None)

    for pen_k in ("presence_penalty", "frequency_penalty"):
        if pen_k in out:
            if _is_number(out[pen_k]):
                out[pen_k] = min(max(float(out[pen_k]), -2.0), 2.0)
            else:
                out.pop(pen_k, None)

    if "stop" in out:
        sv = out["stop"]
        if isinstance(sv, str):
            if not sv:
                out.pop("stop", None)
        elif isinstance(sv, list):
            cleaned_stops = [str(x) for x in sv if isinstance(x, str) and x]
            if cleaned_stops:
                out["stop"] = cleaned_stops
            else:
                out.pop("stop", None)
        else:
            out.pop("stop", None)

    if "top_logprobs" in out:
        tlp = out["top_logprobs"]
        if not (_is_int(tlp) and 0 <= tlp <= 20):
            out.pop("top_logprobs", None)
        elif out.get("logprobs") is False:
            out.pop("top_logprobs", None)
        else:
            out["logprobs"] = True

    if force_upstream_stream:
        out["stream"] = True

    if isinstance(out.get("messages"), list):
        out["messages"] = _normalize_messages(out["messages"])
        if not out["messages"]:
            raise ValueError("No valid messages remain after sanitization")

    session_id = derive_session_id(src, incoming_headers, resolved_model=model, tenant_id=tenant_id)
    call_type = infer_call_type(out.get("messages"))
    message_id = derive_turn_message_id(session_id, out.get("messages"))
    meta = build_vibe_metadata(session_id=session_id, call_type=call_type, message_id=message_id)

    if isinstance(src.get("metadata"), dict):
        merged = {str(k): str(v) for k, v in src["metadata"].items() if v is not None}
        merged.update(meta)
        out["metadata"] = merged
    else:
        out["metadata"] = meta

    extra_headers = {
        "user-agent": VIBE_USER_AGENT,
        "x-affinity": session_id,
        "content-type": "application/json",
        "accept": "text/event-stream" if out.get("stream") else "application/json",
    }
    return out, extra_headers, session_id


def _split_structured_content(content: Any) -> tuple[str | None, str | None]:
    if not isinstance(content, list):
        return (content if isinstance(content, str) else None), None
    text_parts: list[str] = []
    think_parts: list[str] = []
    for chunk in content:
        if not isinstance(chunk, dict):
            continue
        ctype = chunk.get("type")
        if ctype == "thinking":
            thinking = chunk.get("thinking")
            if isinstance(thinking, list):
                for inner in thinking:
                    if isinstance(inner, str):
                        think_parts.append(inner)
                    elif isinstance(inner, dict) and isinstance(inner.get("text"), str):
                        think_parts.append(inner["text"])
            elif isinstance(thinking, str):
                think_parts.append(thinking)
        elif ctype == "text" and isinstance(chunk.get("text"), str):
            text_parts.append(chunk["text"])
    return ("".join(text_parts) if text_parts else None), ("".join(think_parts) if think_parts else None)


def normalize_upstream_response(body: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(body, dict):
        return body
    choices = body.get("choices")
    if isinstance(choices, list):
        for ch in choices:
            if not isinstance(ch, dict):
                continue
            msg = ch.get("message")
            if isinstance(msg, dict) and isinstance(msg.get("content"), list):
                text_out, think_out = _split_structured_content(msg["content"])
                msg["content"] = text_out if text_out is not None else ""
                if think_out:
                    msg["reasoning_content"] = think_out
    return body


def normalize_upstream_sse_chunk(chunk: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(chunk, dict):
        return chunk
    choices = chunk.get("choices")
    if isinstance(choices, list):
        for ch in choices:
            if not isinstance(ch, dict):
                continue
            delta = ch.get("delta")
            if isinstance(delta, dict) and isinstance(delta.get("content"), list):
                text_out, think_out = _split_structured_content(delta["content"])
                if text_out is not None:
                    delta["content"] = text_out
                else:
                    delta.pop("content", None)
                if think_out:
                    delta["reasoning_content"] = think_out
    return chunk


class SSECompletionAggregator:
    """Incremental SSE chunk aggregator (supports n >= 1) without retaining raw chunk lists in memory."""

    def __init__(self, fallback_model: str) -> None:
        self.fallback_model = fallback_model
        self.cmpl_id = ""
        self.created = 0
        self.model = fallback_model
        self.usage: dict[str, Any] | None = None
        self.choices_state: dict[int, dict[str, Any]] = {}
        self.chunk_count = 0

    def feed(self, raw: Any) -> dict[str, Any] | None:
        if not isinstance(raw, dict):
            return None
        self.chunk_count += 1
        if isinstance(raw.get("error"), dict):
            msg = raw["error"].get("message") or json.dumps(raw["error"], ensure_ascii=False)
            raise UpstreamStreamError(f"Upstream stream error: {msg}")
        ch_norm = normalize_upstream_sse_chunk(raw)
        if not self.cmpl_id and ch_norm.get("id"):
            self.cmpl_id = str(ch_norm["id"])
        if not self.created and ch_norm.get("created"):
            self.created = int(ch_norm["created"])
        if ch_norm.get("model"):
            self.model = str(ch_norm["model"])
        if isinstance(ch_norm.get("usage"), dict):
            self.usage = ch_norm["usage"]

        for c in ch_norm.get("choices") or []:
            if not isinstance(c, dict):
                continue
            raw_c_idx = c.get("index")
            c_idx = int(raw_c_idx) if isinstance(raw_c_idx, int) and not isinstance(raw_c_idx, bool) else 0
            st = self.choices_state.setdefault(
                c_idx,
                {
                    "role": "assistant", "content": [], "reasoning": [],
                    "finish_reason": None, "tool_calls": {}, "tc_idx_map": {}, "logprobs_content": [],
                },
            )
            if c.get("finish_reason") is not None:
                st["finish_reason"] = c["finish_reason"]
            lp = c.get("logprobs")
            if isinstance(lp, dict) and isinstance(lp.get("content"), list):
                st["logprobs_content"].extend(lp["content"])
            delta = c.get("delta") or {}
            if not isinstance(delta, dict):
                continue
            if delta.get("role"):
                st["role"] = str(delta["role"])
            if isinstance(delta.get("content"), str):
                st["content"].append(delta["content"])
            if isinstance(delta.get("reasoning_content"), str):
                st["reasoning"].append(delta["reasoning_content"])
            tc_map: dict[int, dict[str, Any]] = st["tool_calls"]
            tc_idx_map: dict[int, int] = st["tc_idx_map"]
            for tc in delta.get("tool_calls") or []:
                if not isinstance(tc, dict):
                    continue
                raw_idx = tc.get("index")
                tc_id = str(tc.get("id") or "")
                if isinstance(raw_idx, int) and not isinstance(raw_idx, bool):
                    mapped_idx = tc_idx_map.get(raw_idx, raw_idx)
                    existing = tc_map.get(mapped_idx)
                    if tc_id and existing is not None and existing.get("id") and existing["id"] != tc_id:
                        matched = next((k for k, v in tc_map.items() if v.get("id") == tc_id), None)
                        tc_idx = matched if matched is not None else ((max(tc_map.keys()) + 1) if tc_map else 0)
                        tc_idx_map[raw_idx] = tc_idx
                    else:
                        tc_idx = mapped_idx
                        tc_idx_map.setdefault(raw_idx, tc_idx)
                elif tc_id:
                    matched = next((k for k, v in tc_map.items() if v.get("id") == tc_id), None)
                    tc_idx = matched if matched is not None else ((max(tc_map.keys()) + 1) if tc_map else 0)
                elif not tc_map:
                    tc_idx = 0
                else:
                    tc_idx = max(tc_map.keys())
                slot = tc_map.setdefault(
                    tc_idx,
                    {"id": "", "type": "function", "function": {"name": "", "arguments": ""}},
                )
                if tc.get("id"):
                    slot["id"] = str(tc["id"])
                if tc.get("type"):
                    slot["type"] = str(tc["type"])
                fn = tc.get("function") or {}
                if isinstance(fn, dict):
                    if fn.get("name"):
                        slot["function"]["name"] += str(fn["name"])
                    if fn.get("arguments"):
                        slot["function"]["arguments"] += str(fn["arguments"])
        return ch_norm

    def finalize(self) -> dict[str, Any]:
        if self.chunk_count == 0:
            raise UpstreamStreamError("Upstream SSE stream returned no data chunks")
        if not self.choices_state:
            raise UpstreamStreamError("Upstream SSE stream contained no choices")

        choices_out: list[dict[str, Any]] = []
        for c_idx in sorted(self.choices_state.keys()):
            st = self.choices_state[c_idx]
            tc_map = st["tool_calls"]
            msg: dict[str, Any] = {
                "role": st["role"],
                "content": "".join(st["content"]) if st["content"] else (None if tc_map else ""),
            }
            if st["reasoning"]:
                msg["reasoning_content"] = "".join(st["reasoning"])
            if tc_map:
                msg["tool_calls"] = [tc_map[k] for k in sorted(tc_map.keys())]
            choice_obj: dict[str, Any] = {
                "index": c_idx,
                "message": msg,
                "finish_reason": st["finish_reason"] or ("tool_calls" if tc_map else "stop"),
            }
            if st["logprobs_content"]:
                choice_obj["logprobs"] = {"content": st["logprobs_content"]}
            choices_out.append(choice_obj)

        result: dict[str, Any] = {
            "id": self.cmpl_id or f"chatcmpl-{uuid.uuid4().hex[:24]}",
            "object": "chat.completion",
            "created": self.created or int(time.time()),
            "model": self.model,
            "choices": choices_out,
        }
        if self.usage is not None:
            result["usage"] = self.usage
        return result


def aggregate_sse_chunks_to_completion(chunks: list[dict[str, Any]], fallback_model: str) -> dict[str, Any]:
    """Aggregate upstream SSE chunks (supporting n >= 1) into an OpenAI chat.completion JSON."""
    agg = SSECompletionAggregator(fallback_model=fallback_model)
    for raw in chunks:
        agg.feed(raw)
    return agg.finalize()
