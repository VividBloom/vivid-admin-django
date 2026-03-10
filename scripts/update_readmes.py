import os
import re
import json

APPS_DIR = r'd:\workspaces\sites\vivid_admin\apps'
README_FILENAME = 'README.md'

# Template for the JS example
JS_EXAMPLE_TEMPLATE = """
#### 前端调用示例

```javascript
/**
 * 接口名称: {name}
 * 目标URL: {url}
 * 请求方法: {method}
 * 运行说明: 请确保项目中已安装 axios (npm install axios)，并已获取有效的认证 Token (如需)。
 * 预期输出: 控制台输出接口响应数据，或在请求失败时输出错误详情。
 */

import axios from 'axios';

// 创建 axios 实例
const client = axios.create({{
    baseURL: 'http://localhost:8000', // 请根据实际环境调整
    timeout: 5000,
    headers: {{
        'Content-Type': 'application/json',
        // 'X-CSRFToken': '...' // 如果使用 Session 认证，请在此添加 CSRF Token
    }}
}});

// 请求参数示例
const requestConfig = {{
    method: '{method}',
    url: '{url}',
    // headers: {{ Authorization: 'Bearer <YOUR_TOKEN>' }}, // 如果需要 JWT 认证
    {payload_key}: {{
        // 在此填写请求参数...
    }}
}};

// 执行请求
async function executeRequest() {{
    try {{
        console.log(`Sending {method} request to {url}...`);
        const response = await client(requestConfig);
        console.log('Response Status:', response.status);
        console.log('Response Data:', JSON.stringify(response.data, null, 2));
    }} catch (error) {{
        if (error.response) {{
            // 服务器返回了状态码，但超出了 2xx 范围
            console.error('Error Status:', error.response.status);
            console.error('Error Data:', error.response.data);
        }} else if (error.request) {{
            // 请求已发出，但没有收到响应
            console.error('No response received:', error.request);
        }} else {{
            // 设置请求时触发了错误
            console.error('Request Error:', error.message);
        }}
    }}
}}

executeRequest();
```
"""

def parse_markdown_table(content):
    """
    Parses markdown tables to find API definitions.
    Returns a list of dicts: {'name':, 'url':, 'method':}
    """
    apis = []
    lines = content.split('\n')
    in_table = False
    
    # Regex to identify the header row of the API table
    # Looking for columns like "接口名称", "URL", "方法"
    header_regex = re.compile(r'\|\s*接口名称\s*\|\s*URL\s*\|\s*方法\s*\|')
    
    for line in lines:
        if header_regex.search(line):
            in_table = True
            continue
        
        if in_table:
            # Check for separator line |---|---|
            if re.match(r'\|\s*:?-+\s*\|', line):
                continue
            
            # Check for end of table (empty line or not starting with |)
            if not line.strip().startswith('|'):
                in_table = False
                continue
                
            # Parse row
            parts = [p.strip() for p in line.strip().split('|') if p]
            # Expected structure based on observed READMEs:
            # | Name | URL | Method | Request | Response | Auth |
            # We need at least 3 columns
            if len(parts) >= 3:
                name = parts[0]
                url = parts[1]
                method = parts[2]
                
                # Clean up method (sometimes it's "PUT/PATCH")
                # We'll take the first one for the example
                method_clean = method.split('/')[0].upper()
                
                apis.append({
                    'name': name,
                    'url': url,
                    'method': method_clean
                })
                
    return apis

def parse_markdown_list(content):
    """
    Parses markdown lists/text to find API definitions (like in downloader app).
    Returns a list of dicts.
    """
    apis = []
    # Regex for downloader style: **接口地址**: `POST /api/download/bilibili/` or similar
    # Also handling: - **接口地址**: `POST /api/download/bilibili/`
    regex = re.compile(r'\*\*接口地址\*\*:\s*`?([A-Z]+)\s+([^`\s]+)`?')
    
    lines = content.split('\n')
    current_section = "Unknown"
    
    for i, line in enumerate(lines):
        # Track simple sections for naming context if needed
        if line.startswith('### '):
            current_section = line.replace('###', '').strip()
            
        match = regex.search(line)
        if match:
            method = match.group(1)
            url = match.group(2)
            name = current_section # Use section title as name
            apis.append({
                'name': name,
                'url': url,
                'method': method,
                'insert_line_index': i + 1 # We might want to insert after this block, but strategy is appending
            })
    return apis

def generate_js_example(api_info):
    name = api_info['name']
    url = api_info['url']
    method = api_info['method'].upper()
    
    payload_key = 'params' if method == 'GET' else 'data'
    
    # We need to escape curly braces in the template for format()
    # Or just use replace.
    # Actually, f-string or format with double braces in template is safer.
    # The template above has double braces {{ }} for literal braces.
    
    example = JS_EXAMPLE_TEMPLATE.format(
        name=name,
        url=url,
        method=method,
        payload_key=payload_key
    )
    return example

def update_readme(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
        
    apis = parse_markdown_table(content)
    apis.extend(parse_markdown_list(content))
    
    if not apis:
        return 0, 0, "No APIs found"

    new_content = content
    added_count = 0
    
    # Check if we already have this section
    section_header = "\n\n## 前端调用示例\n"
    if "## 前端调用示例" not in new_content:
        new_content += section_header
    
    for api in apis:
        # Check if example for this URL already exists to avoid duplicates
        # A simple check: if the URL is present in the "前端调用示例" section or generally after the header
        # But for robustness, just check if the generated block's unique part is present.
        
        # Let's check if "目标URL: {url}" exists in the file AND "请求方法: {method}"
        if f"目标URL: {api['url']}" in new_content and f"请求方法: {api['method']}" in new_content:
            continue
            
        example_code = generate_js_example(api)
        new_content += f"\n### {api['name']} ({api['method']})\n{example_code}\n"
        added_count += 1
        
    if added_count > 0:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
            
    return len(apis), added_count, "Success"

def main():
    report = {
        'total_files': 0,
        'total_apis_found': 0,
        'examples_added': 0,
        'details': []
    }
    
    if not os.path.exists(APPS_DIR):
        print(f"Directory {APPS_DIR} not found.")
        return

    print("Scanning apps directory...")
    for app_name in os.listdir(APPS_DIR):
        app_path = os.path.join(APPS_DIR, app_name)
        readme_path = os.path.join(app_path, README_FILENAME)
        
        if os.path.isdir(app_path) and os.path.exists(readme_path):
            report['total_files'] += 1
            print(f"Processing {app_name}...")
            
            try:
                apis_found, added, msg = update_readme(readme_path)
                report['total_apis_found'] += apis_found
                report['examples_added'] += added
                status = 'Success' if added > 0 or apis_found == 0 else 'Skipped/No Change'
                
                report['details'].append({
                    'app': app_name,
                    'status': status,
                    'apis_found': apis_found,
                    'added': added,
                    'message': msg
                })
                print(f"  -> Found {apis_found} APIs, Added {added} examples.")
                
            except Exception as e:
                report['details'].append({
                    'app': app_name,
                    'status': 'Failed',
                    'error': str(e)
                })
                print(f"Failed to process {app_name}: {e}")

    # Generate Report
    print("\n" + "="*30)
    print("VERIFICATION REPORT")
    print("="*30)
    print(f"Total Apps Scanned: {report['total_files']}")
    print(f"Total APIs Found: {report['total_apis_found']}")
    print(f"Examples Added: {report['examples_added']}")
    print("-" * 30)
    for detail in report['details']:
        msg = detail.get('message') or detail.get('error')
        print(f"[{detail['app']}] Found: {detail.get('apis_found', 0)}, Added: {detail.get('added', 0)} - {detail['status']} ({msg})")
    print("="*30)

if __name__ == '__main__':
    main()
