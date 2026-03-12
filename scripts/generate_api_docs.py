import os
import sys
import textwrap
from collections import defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(ROOT)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.testing")

import django  # noqa: E402

django.setup()

from drf_spectacular.generators import SchemaGenerator  # noqa: E402

APPS_DIR = os.path.join(os.getcwd(), "apps")
MARKER_START = "<!-- AUTO-GENERATED: START -->"
MARKER_END = "<!-- AUTO-GENERATED: END -->"


def app_key_from_path(path: str) -> str | None:
    """
    从 URL 路径推断所属 app：
    - /api/<app>/... -> <app>
    - /api/v1/<app>/... -> <app>
    其他情况返回 None
    """
    parts = [p for p in path.strip("/").split("/") if p]
    if not parts or parts[0] != "api":
        return None
    if len(parts) >= 2 and parts[1] == "v1":
        return parts[2] if len(parts) >= 3 else None
    return parts[1] if len(parts) >= 2 else None


def build_schema():
    gen = SchemaGenerator(title="Vivid Admin API", version="1.0.0")
    schema = gen.get_schema(request=None, public=True)
    # spectacular returns an OpenAPI dict
    return schema


def summarize_request(op) -> dict:
    params = []
    for p in op.get("parameters", []):
        params.append(
            {
                "name": p.get("name"),
                "in": p.get("in"),
                "required": p.get("required", False),
            }
        )
    body_props = []
    req = op.get("requestBody", {})
    content = req.get("content", {}) if isinstance(req, dict) else {}
    app_json = content.get("application/json") or {}
    schema = app_json.get("schema") or {}
    props = schema.get("properties", {}) if isinstance(schema, dict) else {}
    for k, v in props.items():
        typ = v.get("type") or v.get("format") or "object"
        body_props.append({"name": k, "type": typ, "required": k in schema.get("required", [])})
    return {"params": params, "body": body_props}


def axios_example(method, url):
    payload_key = "params" if method.upper() == "GET" else "data"
    return textwrap.dedent(
        f"""
        ```javascript
        import axios from 'axios';

        const client = axios.create({{
          baseURL: 'http://localhost:8000',
          timeout: 5000,
          headers: {{ 'Content-Type': 'application/json' }}
        }});

        async function callApi() {{
          try {{
            const res = await client.request({{
              method: '{method.upper()}',
              url: '{url}',
              {payload_key}: {{}}
            }});
            console.log(res.data); // {{ code, message, data }}
          }} catch (e) {{
            if (e.response) console.error(e.response.data); // 标准化错误 {{ code, message }}
            else console.error(e.message);
          }}
        }}
        callApi();
        ```
        """
    ).strip()


def fetch_example(method, url):
    body = "body: JSON.stringify({})" if method.upper() != "GET" else ""
    return textwrap.dedent(
        f"""
        ```javascript
        async function callApi() {{
          try {{
            const res = await fetch('{url}', {{
              method: '{method.upper()}',
              headers: {{ 'Content-Type': 'application/json' }},
              {body}
            }});
            const data = await res.json();
            console.log(data); // {{ code, message, data }}
          }} catch (e) {{
            console.error(e);
          }}
        }}
        callApi();
        ```
        """
    ).strip()


def render_section(app_name: str, endpoints: list[dict]) -> str:
    endpoints = sorted(endpoints, key=lambda x: (x["path"], x["method"]))
    lines = []
    lines.append(MARKER_START)
    lines.append("## 接口列表")
    lines.append("")
    lines.append("| 接口名称 | URL | 方法 | 简述 |")
    lines.append("| --- | --- | --- | --- |")
    for ep in endpoints:
        name = ep.get("summary") or ep.get("operationId") or f"{ep['method']} {ep['path']}"
        lines.append(f"| {name} | `{ep['path']}` | `{ep['method'].upper()}` | {ep.get('summary','-')} |")
    lines.append("")
    lines.append("## 前端调用示例")
    lines.append("")
    for ep in endpoints:
        name = ep.get("summary") or ep.get("operationId") or f"{ep['method']} {ep['path']}"
        lines.append(f"### {name} ({ep['method'].upper()})")
        lines.append("")
        lines.append("Axios 示例：")
        lines.append(axios_example(ep["method"], ep["path"]))
        lines.append("")
        lines.append("Fetch 示例：")
        lines.append(fetch_example(ep["method"], ep["path"]))
        lines.append("")
    lines.append("## 统一响应格式")
    lines.append("")
    lines.append("所有接口返回以下统一结构：")
    lines.append("")
    lines.append("```json")
    lines.append('{ "code": 200, "message": "success", "data": {} }')
    lines.append("```")
    lines.append("")
    lines.append("错误响应示例：")
    lines.append("")
    lines.append("```json")
    lines.append('{ "code": 400, "message": "参数校验失败", "data": null }')
    lines.append("```")
    lines.append("")
    lines.append("## 常见错误说明")
    lines.append("- 400 参数错误（ValidationError）")
    lines.append("- 401 未认证（NotAuthenticated/InvalidToken）")
    lines.append("- 403 权限不足（PermissionDenied）")
    lines.append("- 404 资源不存在（NotFound/ObjectDoesNotExist）")
    lines.append("- 405 方法不允许（MethodNotAllowed）")
    lines.append("- 429 请求过于频繁（Throttled）")
    lines.append("- 500 服务器内部错误")
    lines.append(MARKER_END)
    return "\n".join(lines) + "\n"


def write_readme(app_dir: str, app_name: str, section: str):
    readme_path = os.path.join(app_dir, "README.md")
    if not os.path.exists(readme_path):
        # 新建
        content = f"# {app_name} 应用\n\n{section}"
        with open(readme_path, "w", encoding="utf-8") as f:
            f.write(content)
        return "created"

    with open(readme_path, "r", encoding="utf-8") as f:
        old = f.read()
    if MARKER_START in old and MARKER_END in old:
        pre = old.split(MARKER_START)[0]
        post = old.split(MARKER_END)[-1]
        new = pre + section + post
    else:
        new = old.rstrip() + "\n\n" + section
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(new)
    return "updated"


def main():
    schema = build_schema()
    paths = schema.get("paths", {})
    by_app = defaultdict(list)

    for path, item in paths.items():
        for method, op in item.items():
            if method.upper() not in {"GET", "POST", "PUT", "PATCH", "DELETE"}:
                continue
            app_key = app_key_from_path(path) or "auth"
            info = {
                "path": path,
                "method": method,
                "summary": op.get("summary"),
                "operationId": op.get("operationId"),
                "request": summarize_request(op),
            }
            by_app[app_key].append(info)

    reports = []
    for app_name in os.listdir(APPS_DIR):
        app_dir = os.path.join(APPS_DIR, app_name)
        if not os.path.isdir(app_dir):
            continue
        # 跳过非应用目录
        if app_name.startswith("_") or app_name.startswith(".") or app_name == "__pycache__":
            continue
        # 简单校验必须文件存在其一
        has_app_indicator = any(
            os.path.exists(os.path.join(app_dir, f)) for f in ("apps.py", "views.py", "urls.py", "models.py")
        )
        if not has_app_indicator:
            continue
        endpoints = by_app.get(app_name, [])
        section = render_section(app_name, endpoints)
        status = write_readme(app_dir, app_name, section)
        reports.append((app_name, status, len(endpoints)))

    # 简要输出
    for app_name, status, count in reports:
        print(f"[{app_name}] {status}, endpoints: {count}")


if __name__ == "__main__":
    sys.exit(main())
