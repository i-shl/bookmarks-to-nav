import re
import datetime
import hashlib
from urllib.parse import urlparse
import glob
import sys
import os
import base64

INPUT = "bookmarks_2026_7_14.html"
OUTPUT = "bookmarks_beautified.html"

if len(sys.argv) > 1:
    INPUT = sys.argv[1]
else:
    # 查找所有 bookmarks_*.html 文件并选择最新的一个
    files = glob.glob("bookmarks_*.html")
    files = [f for f in files if "beautified" not in f and "restored" not in f]
    if files:
        files.sort(key=os.path.getmtime, reverse=True)
        INPUT = files[0]

if not os.path.exists(INPUT):
    print(f"错误：输入书签文件 '{INPUT}' 不存在。")
    sys.exit(1)

print(f"正在将 '{INPUT}' 转换为 '{OUTPUT}'...")

with open(INPUT, "r", encoding="utf-8") as f:
    raw = f.read()
raw = re.sub(r'<!--.*?-->', '', raw, flags=re.DOTALL)
raw = raw.replace('\r\n', '\n').replace('\r', '\n')
lines = [l.strip() for l in raw.split('\n') if l.strip()]

total = [0]

def parse_dl(start):
    """从 lines[start]（即 '<DL><p>'）开始解析。返回 (items, 结束行索引)。"""
    items = []
    i = start + 1
    while i < len(lines):
        ln = lines[i]
        if re.search(r'</DL', ln, re.IGNORECASE):
            return items, i
        m_a = re.search(r'<A\s+HREF="([^"]*)"[^>]*>(.*?)</A>', ln, re.IGNORECASE)
        m_h3 = re.search(r'<H3[^>]*>(.*?)</H3>', ln, re.IGNORECASE)
        if m_a:
            url, name = m_a.group(1), m_a.group(2)
            total[0] += 1
            ic = re.search(r'ICON="([^"]*)"', ln, re.IGNORECASE)
            icsrc = ic.group(1) if ic else ''
            items.append({'type': 'link', 'name': name, 'url': url, 'icon': icsrc})
        elif m_h3:
            fname = m_h3.group(1)
            dl = None
            for j in range(i + 1, len(lines)):
                if re.search(r'<DL', lines[j], re.IGNORECASE):
                    dl = j
                    break
            if dl is not None:
                children, end_dl = parse_dl(dl)
                items.append({'type': 'folder', 'name': fname, 'children': children})
                i = end_dl + 1
                continue
        i += 1
    return items, i

# 查找根 <DL>
root_dl = None
for idx, ln in enumerate(lines):
    if re.search(r'<DL', ln, re.IGNORECASE) and 'H1' not in ln and 'TITLE' not in ln:
        root_dl = idx
        break

tree, _ = parse_dl(root_dl) if root_dl is not None else ([], 0)
# 顶层根文件夹（书签栏 / 其他书签）
roots = tree

counter = [0]

# 为所有文件夹预先分配 ID，以便侧栏和面板匹配
def assign_ids(items):
    for it in items:
        if it['type'] == 'folder':
            counter[0] += 1
            it['fid'] = counter[0]
            assign_ids(it['children'])

assign_ids(roots)

def get_color_for_name(name):
    # 根据名称的哈希生成一个悦目的 HSL 颜色
    h = int(hashlib.md5(name.encode('utf-8', errors='ignore')).hexdigest()[:8], 16) % 360
    # 饱和度 65%，亮度 40% 确保白色文字可读
    return f"hsl({h}, 65%, 40%)"

def get_first_letter(name):
    if not name:
        return "?"
    # 移除首尾空格和表情符号/符号
    clean_name = re.sub(r'[^\w\s\u4e00-\u9fa5]', '', name).strip()
    if not clean_name:
        return name[0].upper() if name else "?"
    return clean_name[0].upper()

def get_domain_and_icon_html(lk):
    try:
        parsed = urlparse(lk['url'])
        domain = parsed.netloc.replace('www.', '') if parsed.netloc else ''
    except Exception:
        domain = ''
        
    icon_src = lk.get('icon', '')
    if icon_src:
        color = get_color_for_name(lk["name"])
        first_letter = get_first_letter(lk["name"])
        icon_html = f'<img class="ci" src="{icon_src}" alt="" onerror="this.style.display=\'none\';this.nextElementSibling.style.display=\'flex\';">'
        fallback_html = f'<div class="ci-fallback" style="background-color: {color}">{first_letter}</div>'
        icon_container = f'<div class="ci-wrapper">{icon_html}{fallback_html}</div>'
    else:
        color = get_color_for_name(lk["name"])
        first_letter = get_first_letter(lk["name"])
        icon_container = f'<div class="ci-wrapper"><div class="ci-fallback" style="display:flex; background-color: {color}">{first_letter}</div></div>'
        
    return domain, icon_container

def count_all_links(folder):
    count = 0
    for child in folder['children']:
        if child['type'] == 'link':
            count += 1
        elif child['type'] == 'folder':
            count += count_all_links(child)
    return count

def build2(items, trail):
    sb = []
    pn = []
    for it in items:
        if it['type'] == 'folder':
            fid = it['fid']
            child_sb, child_pn = build2(it['children'], trail + [it['name']])
            has_child = any(c['type'] == 'folder' for c in it['children'])
            sb.append(
                f'<div class="tn">'
                f'<div class="tr" data-id="{fid}">'
                f'<span class="ar">{"▸" if has_child else ""}</span>'
                f'<span class="fi">📁</span>'
                f'<span class="fn">{it["name"]}</span></div>'
                f'<div class="tc">{child_sb}</div></div>')
            
            cards_list = []
            for lk in it['children']:
                if lk['type'] == 'link':
                    domain, icon_html = get_domain_and_icon_html(lk)
                    safe_name = lk["name"].replace('"', '&quot;')
                    cards_list.append(
                        f'<a class="card" href="{lk["url"]}" target="_blank">'
                        f'{icon_html}'
                        f'<div class="card-info">'
                        f'<span class="ct" title="{safe_name}">{lk["name"]}</span>'
                        f'<span class="cd">{domain}</span>'
                        f'</div></a>'
                    )
            links = ''.join(cards_list)
            
            crumb = ' / '.join(trail + [it['name']])
            links_count = count_all_links(it)
            pn.append(
                f'<section class="panel" data-id="{fid}" data-path="{crumb}">'
                f'<div class="panel-header">'
                f'<h2>{it["name"]}</h2>'
                f'<span class="search-count">共 {links_count} 个书签</span>'
                f'</div>'
                f'<div class="grid">{links}</div>'
                f'</section>')
            pn.extend(child_pn)
    return ''.join(sb), ''.join(pn)

sidebar_html, panels_html = build2(roots, [])

today = datetime.date.today()
first_id = roots[0]['fid'] if roots and roots[0]['type'] == 'folder' else ''

# 读取 Chrome 插件图标，base64 内嵌到 HTML（保持单文件零依赖）
_icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'extension', 'icons', 'icon128.png')
try:
    with open(_icon_path, 'rb') as _f:
        _icon_b64 = base64.b64encode(_f.read()).decode('ascii')
    icon_data_uri = f'data:image/png;base64,{_icon_b64}'
except Exception:
    icon_data_uri = ''

html_out = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>书签导航</title>
<link rel="icon" type="image/png" href="{icon_data_uri}">
<style>
@import url('https://fonts.googleapis.com/css2?family=Fira+Mono&family=Inter:wght@400;500;600;700&display=swap');

:root {{
  --bg-app: #faf8f5;
  --bg-sidebar: #f2eee6;
  --bg-card: #ffffff;
  --bg-card-hover: #faf8f5;
  --bg-hover: rgba(0, 0, 0, 0.025);
  --bg-active: rgba(194, 89, 63, 0.08);
  --border-color: #e6dfd3;
  --border-color-hover: #c2593f;
  --text-main: #1e1e1e;
  --text-muted: #7a756f;
  --text-active: #c2593f;
  --primary-color: #c2593f;
  --font-sans: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  --font-mono: 'Fira Mono', monospace;
  --radius-lg: 8px;
  --radius-md: 6px;
  --radius-sm: 4px;
}}

[data-theme="dark"] {{
  --bg-app: #151516;
  --bg-sidebar: #1d1d1f;
  --bg-card: #222224;
  --bg-card-hover: #29292b;
  --bg-hover: rgba(255, 255, 255, 0.03);
  --bg-active: rgba(224, 122, 95, 0.12);
  --border-color: #2d2d2f;
  --border-color-hover: #e07a5f;
  --text-main: #e2e2e4;
  --text-muted: #8b8b8d;
  --text-active: #e07a5f;
  --primary-color: #e07a5f;
}}

*{{margin:0;padding:0;box-sizing:border-box}}
body{{font-family:var(--font-sans);background:var(--bg-app);color:var(--text-main);height:100vh;overflow:hidden;transition:background 0.3s, color 0.3s}}
.app{{display:flex;height:100vh}}

/* 左侧目录树 */
.sidebar{{width:fit-content;min-width:300px;max-width:480px;flex-shrink:0;background:var(--bg-sidebar);border-right:1px solid var(--border-color);
  display:flex;flex-direction:column;transition:background 0.3s, border-color 0.3s}}
.side-head{{padding:16px 20px;font-size:15px;font-weight:600;color:var(--text-main);
  border-bottom:1px solid var(--border-color);display:flex;align-items:center;gap:10px}}
.side-head .logo{{font-size:18px}}
.tree{{flex:1;overflow-y:auto;padding:12px 14px;scrollbar-width:thin;scrollbar-color:var(--border-color) transparent}}
.tree::-webkit-scrollbar{{width:4px}}
.tree::-webkit-scrollbar-thumb{{background:var(--border-color);border-radius:4px}}

.tn{{margin:1px 0}}
.tr{{display:flex;align-items:center;gap:6px;padding:7px 10px;border-radius:var(--radius-md);
  cursor:pointer;font-size:13px;color:var(--text-main);transition:all .15s ease;user-select:none}}
.tr:hover{{background:var(--bg-hover)}}
.tr.active{{background:var(--bg-active);color:var(--text-active);font-weight:600}}
.ar{{width:16px;height:16px;display:inline-flex;align-items:center;justify-content:center;
  font-size:20px;color:var(--text-muted);flex-shrink:0;transition:transform .15s ease}}
.tn.expanded>.tr>.ar{{transform:rotate(90deg)}}
.fi{{font-size:13px;flex-shrink:0;color:var(--text-muted)}}
.tr.active>.fi{{color:var(--text-active)}}
.fn{{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:1}}
.tc{{display:none;padding-left:12px;margin-left:14px;border-left:1px solid var(--border-color)}}
.tn.expanded>.tc{{display:block}}

/* 右侧主区域 */
.main{{flex:1;overflow:hidden;display:flex;flex-direction:column}}
.top-bar{{flex-shrink:0;height:56px;background:var(--bg-app);border-bottom:1px solid var(--border-color);
  display:flex;align-items:center;padding:0 28px;gap:16px;transition:background 0.3s, border-color 0.3s}}
.crumbs-text{{font-size:13px;font-weight:500;color:var(--text-main);flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
.crumbs-text span{{color:var(--text-muted);font-weight:400;margin-right:2px}}

/* 搜索栏 */
.search-wrapper{{position:relative;width:100%;max-width:280px;display:flex;align-items:center}}
.search-wrapper input{{width:100%;padding:6px 30px 6px 30px;font-size:13px;border-radius:var(--radius-md);
  border:1px solid var(--border-color);background:var(--bg-card);color:var(--text-main);outline:none;transition:all 0.15s ease}}
.search-wrapper input:focus{{border-color:var(--primary-color)}}
.search-icon{{position:absolute;left:10px;font-size:11px;color:var(--text-muted);pointer-events:none}}
.clear-search{{position:absolute;right:8px;border:none;background:transparent;color:var(--text-muted);
  font-size:14px;cursor:pointer;display:none;align-items:center;justify-content:center;width:18px;height:18px;border-radius:50%}}
.clear-search:hover{{color:var(--text-main)}}

/* 网页搜索框（在书签展示区上方） */
.web-search-bar{{flex-shrink:0;padding:18px 32px 14px;border-bottom:1px solid var(--border-color);
  display:flex;justify-content:center;background:var(--bg-app);transition:background 0.3s, border-color 0.3s}}
.web-search-wrapper{{position:relative;display:flex;align-items:center;width:100%;max-width:680px;
  background:var(--bg-card);border:1px solid var(--border-color);border-radius:var(--radius-lg);
  overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,0.02);transition:all 0.15s ease}}
.web-search-wrapper:focus-within{{border-color:var(--primary-color);box-shadow:0 0 0 3px var(--bg-active)}}
.engine-select{{appearance:none;-webkit-appearance:none;background:transparent;border:none;border-right:1px solid var(--border-color);
  padding:10px 28px 10px 14px;font-size:13px;font-family:var(--font-sans);color:var(--text-main);
  cursor:pointer;outline:none;flex-shrink:0;font-weight:500;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='10' height='10' viewBox='0 0 10 10'><path fill='%237a756f' d='M2 4l3 3 3-3z'/></svg>");
  background-repeat:no-repeat;background-position:right 10px center}}
.engine-select option{{background:var(--bg-card);color:var(--text-main)}}
#webSearchInput{{flex:1;padding:11px 14px;font-size:14px;border:none;background:transparent;
  color:var(--text-main);outline:none;font-family:var(--font-sans)}}
#webSearchInput::placeholder{{color:var(--text-muted)}}
.web-search-btn{{border:none;background:var(--primary-color);color:#fff;width:48px;height:100%;cursor:pointer;
  display:flex;align-items:center;justify-content:center;font-size:15px;transition:opacity 0.15s ease;flex-shrink:0}}
.web-search-btn:hover{{opacity:0.85}}

.theme-toggle{{background:transparent;border:1px solid var(--border-color);border-radius:var(--radius-md);
  width:32px;height:32px;cursor:pointer;display:flex;align-items:center;justify-content:center;
  color:var(--text-main);font-size:14px;transition:all 0.15s ease}}
.theme-toggle:hover{{background:var(--bg-hover);border-color:var(--text-muted)}}

.menu-btn{{display:none;align-items:center;justify-content:center;background:transparent;
  border:1px solid var(--border-color);border-radius:var(--radius-md);width:32px;height:32px;
  cursor:pointer;color:var(--text-main);font-size:15px}}
.menu-btn:hover{{background:var(--bg-hover)}}

.close-btn{{display:none;width:28px;height:28px;border:none;background:transparent;
  border-radius:var(--radius-sm);font-size:18px;cursor:pointer;align-items:center;justify-content:center;
  color:var(--text-muted)}}
.close-btn:hover{{background:var(--bg-hover);color:var(--text-main)}}

.welcome{{flex:1;display:flex;align-items:center;justify-content:center;
  flex-direction:column;color:var(--text-muted);line-height:1.5;text-align:center;padding:40px}}
.welcome .big{{font-size:48px;margin-bottom:16px;filter:grayscale(0.2)}}
.welcome h1{{font-size:22px;font-weight:500;color:var(--text-main);margin-bottom:8px;letter-spacing:-0.2px}}
.welcome p{{font-size:13px;max-width:360px;margin:0 auto;color:var(--text-muted)}}

.panel{{display:none;flex:1;overflow-y:auto;padding:24px 32px}}
.panel.active{{display:block}}

.panel-header{{margin-bottom:20px;border-bottom:1px solid var(--border-color);padding-bottom:12px;
  display:flex;align-items:center;justify-content:between}}
.panel-header h2{{font-size:17px;font-weight:600;color:var(--text-main);letter-spacing:-0.2px}}
.search-count{{font-size:11px;color:var(--text-muted);margin-left:auto;font-family:var(--font-mono);background:var(--bg-hover);padding:2px 8px;border-radius:4px}}

.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));
  gap:14px;margin-bottom:24px}}

.card{{display:flex;align-items:center;gap:12px;padding:12px 14px;background:var(--bg-card);
  border:1px solid var(--border-color);border-radius:var(--radius-lg);text-decoration:none;
  color:var(--text-main);transition:all 0.15s ease;overflow:hidden;
  box-shadow:none;position:relative;min-height:74px}}
.card:hover{{background:var(--bg-card-hover);border-color:var(--primary-color);
  box-shadow:0 2px 8px rgba(0,0,0,0.02)}}

.ci-wrapper{{position:relative;width:28px;height:28px;flex-shrink:0;display:flex;
  align-items:center;justify-content:center;border-radius:var(--radius-sm);overflow:hidden;
  background:var(--bg-hover);border:1px solid var(--border-color)}}
.ci{{width:100%;height:100%;object-fit:contain;padding:4px;background:transparent}}
.ci-fallback{{position:absolute;inset:0;display:none;align-items:center;justify-content:center;
  color:#fff;font-weight:600;font-size:12px}}

.card-info{{display:flex;flex-direction:column;gap:2px;min-width:0;flex:1}}
.ct{{font-size:13px;font-weight:500;line-height:1.4;color:var(--text-main);
  display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;
  overflow:hidden;word-break:break-all;transition:color 0.15s}}
.card:hover .ct{{color:var(--primary-color)}}
.cd{{font-size:10.5px;color:var(--text-muted);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-family:var(--font-mono)}}

/* 移动端 */
@media(max-width:768px){{
  .sidebar{{position:fixed;left:0;top:0;bottom:0;width:100vw;max-width:100vw;
    z-index:1002;transform:translateX(-100%);transition:transform .2s ease;
    box-shadow:none}}
  .sidebar.open{{transform:translateX(0);box-shadow:none}}
  .menu-btn{{display:flex}}
  .close-btn{{display:flex;width:32px;height:32px;font-size:20px}}
  .top-bar{{padding:0 16px}}
  .search-wrapper{{max-width:170px}}
  .web-search-bar{{padding:14px 16px}}
  .engine-select{{padding:10px 24px 10px 10px;font-size:12px}}
  .panel{{padding:16px}}
  .grid{{grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:10px}}
  .overlay{{display:none;position:fixed;inset:0;background:rgba(0,0,0,0.3);z-index:1001}}
  .overlay.show{{display:block}}
}}
</style>
</head>
<body>
<div class="overlay" id="overlay"></div>
<div class="app">
  <aside class="sidebar" id="sidebar">
    <div class="side-head">
      <img class="logo" src="{icon_data_uri}" alt="logo" style="width:18px;height:18px">
      <span style="flex:1">我的书签</span>
      <button class="close-btn" id="closeBtn">×</button>
    </div>
    <div class="tree">{sidebar_html}</div>
  </aside>
  <main class="main" id="main">
    <div class="top-bar">
      <button class="menu-btn" id="menuBtn">☰</button>
      <div class="crumbs-text" id="crumbsText">我的书签</div>
      <div class="search-wrapper">
        <input type="text" id="searchInput" placeholder="搜索 {total[0]} 个书签..." autocomplete="off">
        <span class="search-icon">🔍</span>
        <button class="clear-search" id="clearSearch">×</button>
      </div>
      <button class="theme-toggle" id="themeToggle" title="切换主题">🌙</button>
    </div>

    <!-- 网页搜索框（在书签展示区上方） -->
    <div class="web-search-bar" id="webSearchBar">
      <div class="web-search-wrapper">
        <select id="searchEngineSelect" class="engine-select" title="选择搜索引擎">
          <option value="google">Google</option>
          <option value="bing">Bing</option>
          <option value="duckduckgo">DuckDuckGo</option>
          <option value="brave">Brave</option>
          <option value="baidu">Baidu</option>
        </select>
        <input type="text" id="webSearchInput" placeholder="使用 Google 搜索网页..." autocomplete="off">
        <button id="webSearchBtn" class="web-search-btn" title="搜索">🔍</button>
      </div>
    </div>

    <div class="welcome" id="welcome">
      <img class="big" src="{icon_data_uri}" alt="logo" style="width:48px;height:48px">
      <h1>我的书签导航</h1>
      <p style="margin-top:8px">点击左侧目录树查看分类书签</p>
      <p style="font-size:12px;opacity:0.8;margin-top:6px;font-family:var(--font-mono)">共收录 {total[0]} 个书签 · 导出日期 {today.strftime('%Y-%m-%d')}</p>
    </div>
    {panels_html}
    
    <!-- 搜索结果面板 -->
    <section class="panel" id="searchPanel">
      <div class="panel-header">
        <h2>搜索结果</h2>
        <span class="search-count" id="searchCount">共找到 0 个结果</span>
      </div>
      <div class="grid" id="searchGrid"></div>
    </section>
  </main>
</div>
<script>
var firstId = "{first_id}";

// 主题管理
var themeToggle = document.getElementById('themeToggle');
var currentTheme = localStorage.getItem('theme') || (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');

function setTheme(theme) {{
  document.documentElement.setAttribute('data-theme', theme);
  localStorage.setItem('theme', theme);
  if(themeToggle) {{
    themeToggle.textContent = theme === 'dark' ? '☀️' : '🌙';
    themeToggle.title = theme === 'dark' ? '切换至亮色模式' : '切换至暗色模式';
  }}
}}
setTheme(currentTheme);
if(themeToggle) {{
  themeToggle.addEventListener('click', function() {{
    var newTheme = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    setTheme(newTheme);
  }});
}}

// 网页搜索栏
var ENGINES = {{
  google: {{ name: 'Google', url: 'https://www.google.com/search?q=' }},
  bing: {{ name: 'Bing', url: 'https://www.bing.com/search?q=' }},
  duckduckgo: {{ name: 'DuckDuckGo', url: 'https://duckduckgo.com/?q=' }},
  baidu: {{ name: 'Baidu', url: 'https://www.baidu.com/s?wd=' }},
  brave: {{ name: 'Brave', url: 'https://search.brave.com/search?q=' }}
}};
var DEFAULT_ENGINE = 'google';
var engineSelect = document.getElementById('searchEngineSelect');
var webSearchInput = document.getElementById('webSearchInput');
var webSearchBtn = document.getElementById('webSearchBtn');

function updateWebPlaceholder() {{
  if (!webSearchInput || !engineSelect) return;
  var engine = ENGINES[engineSelect.value] || ENGINES[DEFAULT_ENGINE];
  webSearchInput.setAttribute('placeholder', '使用 ' + engine.name + ' 搜索网页...');
}}

function performWebSearch() {{
  var query = (webSearchInput.value || '').trim();
  if (!query) return;
  var engine = ENGINES[engineSelect.value] || ENGINES[DEFAULT_ENGINE];
  // ponytail: 静态 HTML 没有 chrome.tabs，直接 window.open 新标签页打开
  window.open(engine.url + encodeURIComponent(query), '_blank');
}}

if (engineSelect && webSearchInput && webSearchBtn) {{
  // 恢复上次选择的搜索引擎（替代 chrome.storage）
  var savedEngine = localStorage.getItem('webSearchEngine');
  if (savedEngine && ENGINES[savedEngine]) engineSelect.value = savedEngine;
  updateWebPlaceholder();

  engineSelect.addEventListener('change', function() {{
    updateWebPlaceholder();
    localStorage.setItem('webSearchEngine', engineSelect.value);
    webSearchInput.focus();
  }});

  webSearchInput.addEventListener('keydown', function(e) {{
    if (e.key === 'Enter' || e.keyCode === 13) {{
      e.preventDefault();
      performWebSearch();
    }}
  }});

  webSearchBtn.addEventListener('click', performWebSearch);
}}

// 文件夹切换
function select(id){{
  // 如果当前处于搜索状态，切换文件夹时清除搜索
  if(searchInput && searchInput.value !== '') {{
    searchInput.value = '';
    doSearch();
  }}

  document.querySelectorAll('.panel').forEach(function(p){{p.classList.remove('active');}});
  document.querySelectorAll('.tr').forEach(function(t){{t.classList.remove('active');}});
  var panel = document.querySelector('.panel[data-id="'+id+'"]');
  var tr = document.querySelector('.tr[data-id="'+id+'"]');
  if(panel) panel.classList.add('active');
  if(tr){{ tr.classList.add('active'); ensureVisible(tr); }}
  var wel = document.getElementById('welcome');
  var crumbsText = document.getElementById('crumbsText');
  if(panel){{
    if(wel) wel.style.display = 'none';
    if(crumbsText) crumbsText.innerHTML = '<span>当前目录：</span>' + panel.getAttribute('data-path');
  }}else{{
    if(wel) wel.style.display = 'flex';
    if(crumbsText) crumbsText.innerHTML = '我的书签';
  }}
  // 移动端选中后关闭侧栏
  if(window.innerWidth <= 768){{ closeSidebar(); }}
}}

function ensureVisible(tr){{
  // 展开所有祖先节点
  var p = tr.parentElement;
  while(p && p.classList){{
    if(p.classList.contains('tn')) p.classList.add('expanded');
    p = p.parentElement;
  }}
  tr.scrollIntoView({{block:'nearest'}});
}}

document.querySelectorAll('.tr').forEach(function(tr){{
  tr.addEventListener('click', function(e){{
    // 点击箭头只展开/收起
    var isArrow = e.target.classList.contains('ar');
    if(isArrow){{
      e.stopPropagation();
      tr.parentElement.classList.toggle('expanded');
      return;
    }}
    select(tr.getAttribute('data-id'));
    // 选中时自动展开子项
    tr.parentElement.classList.add('expanded');
  }});
}});

// 移动端侧栏操作
var sidebar=document.getElementById('sidebar'), overlay=document.getElementById('overlay');
var menuBtn=document.getElementById('menuBtn'), closeBtn=document.getElementById('closeBtn');
function openSidebar(){{sidebar.classList.add('open');overlay.classList.add('show');}}
function closeSidebar(){{sidebar.classList.remove('open');overlay.classList.remove('show');}}
if(menuBtn) menuBtn.addEventListener('click',openSidebar);
if(closeBtn) closeBtn.addEventListener('click',closeSidebar);
if(overlay) overlay.addEventListener('click',closeSidebar);

// 搜索功能
var searchInput = document.getElementById('searchInput');
var clearSearch = document.getElementById('clearSearch');
var searchPanel = document.getElementById('searchPanel');
var searchGrid = document.getElementById('searchGrid');
var searchCount = document.getElementById('searchCount');
var welcome = document.getElementById('welcome');

// 收集所有书签数据
var bookmarks = [];
document.querySelectorAll('.panel[data-id] .card').forEach(function(card) {{
  var url = card.getAttribute('href');
  var name = card.querySelector('.ct').textContent;
  var domain = card.querySelector('.cd') ? card.querySelector('.cd').textContent : '';
  var iconHtml = card.querySelector('.ci-wrapper').innerHTML;
  bookmarks.push({{
    url: url,
    name: name,
    domain: domain,
    iconHtml: iconHtml,
    panelId: card.closest('.panel').getAttribute('data-id')
  }});
}});

var activeBeforeSearch = null;

function doSearch() {{
  var query = searchInput.value.trim().toLowerCase();
  if (query === '') {{
    if(clearSearch) clearSearch.style.display = 'none';
    if(searchPanel) searchPanel.classList.remove('active');
    
    // 恢复之前的状态
    if (activeBeforeSearch) {{
      select(activeBeforeSearch);
    }} else {{
      document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
      document.querySelectorAll('.tr').forEach(t => t.classList.remove('active'));
      if (welcome) welcome.style.display = 'flex';
      var crumbsText = document.getElementById('crumbsText');
      if (crumbsText) crumbsText.textContent = '我的书签';
    }}
    return;
  }}
  
  if(clearSearch) clearSearch.style.display = 'flex';
  
  // 保存搜索前的激活状态
  var activePanel = document.querySelector('.panel.active:not(#searchPanel)');
  if (activePanel) {{
    activeBeforeSearch = activePanel.getAttribute('data-id');
  }}
  
  // 隐藏所有面板与欢迎页
  document.querySelectorAll('.panel').forEach(function(p) {{
    p.classList.remove('active');
  }});
  if (welcome) welcome.style.display = 'none';
  
  // 过滤数据
  var results = bookmarks.filter(function(b) {{
    return b.name.toLowerCase().indexOf(query) !== -1 || 
           b.domain.toLowerCase().indexOf(query) !== -1 || 
           b.url.toLowerCase().indexOf(query) !== -1;
  }});
  
  // 渲染搜索结果
  if(searchGrid) {{
    searchGrid.innerHTML = '';
    if (results.length === 0) {{
      searchGrid.innerHTML = '<div class="no-results" style="grid-column:1/-1;text-align:center;padding:40px;color:var(--text-muted);font-size:14px">未找到匹配的书签</div>';
      if(searchCount) searchCount.textContent = '共找到 0 个结果';
    }} else {{
      results.forEach(function(b) {{
        var card = document.createElement('a');
        card.className = 'card';
        card.href = b.url;
        card.target = '_blank';
        card.innerHTML = '<div class="ci-wrapper">' + b.iconHtml + '</div>' +
                         '<div class="card-info">' +
                         '<span class="ct" title="' + b.name.replace(/"/g, '&quot;') + '">' + b.name + '</span>' +
                         '<span class="cd">' + b.domain + '</span>' +
                         '</div>';
        searchGrid.appendChild(card);
      }});
      if(searchCount) searchCount.textContent = '共找到 ' + results.length + ' 个结果';
    }}
  }}
  
  var crumbsText = document.getElementById('crumbsText');
  if (crumbsText) crumbsText.innerHTML = '<span>搜索结果：</span>"' + query + '"';
  if(searchPanel) searchPanel.classList.add('active');
}}

if (searchInput) {{
  searchInput.addEventListener('input', doSearch);
}}
if (clearSearch) {{
  clearSearch.addEventListener('click', function() {{
    searchInput.value = '';
    doSearch();
  }});
}}

// 默认选中第一个文件夹
if(firstId) select(firstId);
</script>
</body>
</html>"""

with open(OUTPUT, 'w', encoding='utf-8') as f:
    f.write(html_out)
print(f"完成！共 {total[0]} 个书签，{counter[0]} 个文件夹")
