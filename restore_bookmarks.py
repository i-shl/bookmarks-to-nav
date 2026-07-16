import sys
import os
from html.parser import HTMLParser

class BeautifiedHTMLParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.panels = []
        self.current_panel = None
        self.current_link = None
        
        self.in_ct = False
        self.in_cd = False
        self.capture_text = ""

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        
        if tag == 'section' and attrs_dict.get('class') == 'panel':
            fid = attrs_dict.get('data-id')
            path = attrs_dict.get('data-path', '')
            path_parts = [p.strip() for p in path.split('/') if p.strip()]
            self.current_panel = {
                'fid': fid,
                'path': path_parts,
                'links': []
            }
            self.panels.append(self.current_panel)
            
        elif tag == 'a' and attrs_dict.get('class') == 'card':
            if self.current_panel is not None:
                self.current_link = {
                    'type': 'link',
                    'url': attrs_dict.get('href', ''),
                    'name': '',
                    'icon': ''
                }
                self.current_panel['links'].append(self.current_link)
                
        elif tag == 'img' and attrs_dict.get('class') == 'ci':
            if self.current_link is not None:
                self.current_link['icon'] = attrs_dict.get('src', '')
                
        elif tag == 'span' and attrs_dict.get('class') == 'ct':
            self.in_ct = True
            self.capture_text = ""
            
        elif tag == 'span' and attrs_dict.get('class') == 'cd':
            self.in_cd = True
            self.capture_text = ""

    def handle_endtag(self, tag):
        if tag == 'section':
            self.current_panel = None
        elif tag == 'a':
            self.current_link = None
        elif tag == 'span':
            if self.in_ct:
                self.in_ct = False
                if self.current_link is not None:
                    self.current_link['name'] = self.capture_text.strip()
            elif self.in_cd:
                self.in_cd = False

    def handle_data(self, data):
        if self.in_ct or self.in_cd:
            self.capture_text += data

def reconstruct_tree(panels):
    # 按路径长度排序，确保父文件夹先处理
    panels.sort(key=lambda x: len(x['path']))
    root = {'type': 'folder', 'name': 'root', 'children': []}
    
    def add_to_tree(tree_node, path_parts, links):
        if not path_parts:
            tree_node['children'].extend(links)
            return
        
        current_part = path_parts[0]
        found_folder = None
        for child in tree_node['children']:
            if child['type'] == 'folder' and child['name'] == current_part:
                found_folder = child
                break
        
        if not found_folder:
            found_folder = {'type': 'folder', 'name': current_part, 'children': []}
            tree_node['children'].append(found_folder)
            
        add_to_tree(found_folder, path_parts[1:], links)
    
    for p in panels:
        add_to_tree(root, p['path'], p['links'])
    
    return root['children']

def generate_netscape_html(tree_nodes, indent=0):
    lines = []
    space = ' ' * indent
    for item in tree_nodes:
        if item['type'] == 'link':
            icon_str = f' ICON="{item["icon"]}"' if item.get('icon') else ''
            lines.append(f'{space}<DT><A HREF="{item["url"]}"{icon_str}>{item["name"]}</A>')
        elif item['type'] == 'folder':
            lines.append(f'{space}<DT><H3>{item["name"]}</H3>')
            lines.append(f'{space}<DL><p>')
            lines.extend(generate_netscape_html(item['children'], indent + 4))
            lines.append(f'{space}</DL><p>')
    return lines

def main():
    input_file = "bookmarks_beautified.html"
    output_file = "bookmarks_restored.html"
    
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
    if len(sys.argv) > 2:
        output_file = sys.argv[2]
        
    if not os.path.exists(input_file):
        print(f"错误：输入文件 '{input_file}' 不存在。")
        sys.exit(1)
        
    print(f"正在读取 '{input_file}'...")
    with open(input_file, 'r', encoding='utf-8') as f:
        html_content = f.read()
        
    print("正在解析 HTML...")
    parser = BeautifiedHTMLParser()
    parser.feed(html_content)
    
    print(f"重建了 {len(parser.panels)} 个文件夹。")
    tree = reconstruct_tree(parser.panels)
    
    print("正在生成 Netscape 书签格式...")
    header = """<!DOCTYPE NETSCAPE-Bookmark-file-1>
<!-- This is an automatically generated file.
     It will be read and overwritten.
     DO NOT EDIT! -->
<META HTTP-EQUIV="Content-Type" CONTENT="text/html; charset=UTF-8">
<TITLE>书签</TITLE>
<H1>书签</H1>
<DL><p>
"""
    body_lines = generate_netscape_html(tree, 4)
    footer = "</DL><p>\n"
    
    output_content = header + '\n'.join(body_lines) + '\n' + footer
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(output_content)
        
    print(f"成功还原书签到 '{output_file}'!")

if __name__ == "__main__":
    main()
