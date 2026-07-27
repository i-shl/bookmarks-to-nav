# bookmarks-to-nav

> 将浏览器书签转换为高颜值导航页 —— 双形态：零依赖 Python 脚本（单文件静态 HTML）+ Chrome 扩展（新标签页）。保留无限层级目录，一键转换一键还原。

[English](README.md) | 中文

![Python](https://img.shields.io/badge/Python-3.6+-blue?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)

---

## 你有没有一个用了几年、攒了上百上千个网站的浏览器收藏夹？

Chrome 能保存，但是保存的 HTML 不好用；想转换成导航页面，又往往会破坏原本精心维护的目录结构。

所以我做了这个工具：把浏览器书签一键转换成导航网站，保留无限层级目录，支持还原为 Chrome 的 HTML 书签。

本项目不试图成为一个复杂的书签管理平台，而是专注解决书签数据转换和结构保持问题，我提供一个最小可用实现，让用户可以在这个基础上自由构建自己的书签工作流。

- 比如有的人喜欢做成桌面软件来实现一键转换，而不是现在的脚本
- 有的人喜欢做成类似于 itab 这样的导航页，里边可以添加搜索框、天气、壁纸、常用网站等功能
- 有的人喜欢加入 AI 进行增强，比如 AI 自动分类、生成标签、推荐类似网站等等

## 痛点

> 市面上的大多数工具是：Chrome 书签 -> 导出 HTML -> 导入工具 -> 生成导航，然后就没有了。

- 这些大多数工具都是：一级目录还能处理，多级目录直接扁平化，丢失分类关系，导致原来的组织方式丢失
- 转换后无法恢复，老用户几百上千收藏无法迁移

> 我想解决的是另一个问题：如何让用户多年积累的书签资产保持完整，并且自由流向任何他们喜欢的形式。

## 项目壁垒

- **完整性**：无限层级保留、保留原始书签树结构，不改变用户多年积累的信息架构（杀手级功能）
- **可逆性**：导航页 ↔ Chrome HTML 书签双向转换（杀手级功能）
- **拓展性**：脚本文件简单，用户可自由拓展增加功能，简单的单 HTML 文件，随时上传服务器即可访问
- **体验感**：脚本一键快速转换，favicon 自动获取、移动端适配、全局搜索、黑夜模式

---

## 功能特性

- **一键转换** — 将浏览器导出的书签一键转换为精美导航页
- **无限层级** — 完整支持无限层级文件夹嵌套，目录层级再深也不丢失
- **一键还原** — 将导航页还原为标准书签格式，可直接导入回浏览器
- **深浅主题** — 支持主题切换，自动记住偏好
- **全局搜索** — 实时搜索全部书签（名称、域名、URL）
- **树形目录** — 可折叠展开的树形侧栏，完整保留原有目录层级
- **响应式** — PC / 平板 / 手机自适应，移动端全屏目录
- **智能图标** — 自动提取 favicon，失败时显示彩色首字母头像
- **域名显示** — 每个书签下方自动显示精简域名
- **递归统计** — 每个文件夹递归统计所有子孙书签总数
- **零依赖** — 纯 Python 标准库，无需安装任何第三方包
- **自动识别** — 自动检测当前目录下最新的书签导出文件

---

## 📸 预览

### 原始书签文件
![原始书签](html-converter/bookmarks_2026_7_14.png)

### 转换后的导航页
![转换后的导航页](html-converter/bookmarks_beautified.png)

### 浅色模式
暖色纸质底色 + 陶土色高亮

### 深色模式
碳黑墨色 + 柔和橙色高亮

---

## 快速开始

### 方案 1：双击运行（Windows）

1. 从浏览器导出书签（Chrome：书签管理器 -> `...` -> 导出书签）
2. 将导出的 `bookmarks_*.html` 放到 `html-converter/` 目录下
3. 双击运行 `html-converter/bookmarks-to-nav.bat`
4. 打开生成的 `html-converter/bookmarks_beautified.html` 即可浏览

### 方案 2：命令行（跨平台）

适用于 **Windows、macOS、Linux**：

```bash
# 先进入 html-converter 目录
cd html-converter

# 转换书签（自动检测最新文件）
python3 convert_bookmarks.py

# 指定输入文件
python3 convert_bookmarks.py my_bookmarks.html

# 还原为浏览器标准书签
python3 restore_bookmarks.py bookmarks_beautified.html bookmarks_restored.html
```

> 注意：macOS/Linux 用户请确保已安装 Python 3 并使用 `python3` 命令

### 方案 3：Chrome 扩展（新标签页）

1. 打开 Chrome，进入 `chrome://extensions/`
2. 开启右上角"开发者模式"
3. 点击"加载已解压的扩展程序"，选择 `extension/` 目录
4. 打开新标签页，书签导航页即出现
5. 点击扩展图标可导入书签（从浏览器读取或上传 HTML 文件）

---

## 项目结构

```
bookmarks-to-nav/
├── extension/                        # Chrome 插件（新标签页）
│   ├── icons/                        # 插件图标
│   ├── js/                           # 新标签页逻辑（解析 / 存储 / 搜索）
│   ├── manifest.json
│   ├── newtab.html / newtab.css
│   └── popup.html / popup.js
├── html-converter/                   # Python 脚本：静态 HTML 转换
│   ├── bookmarks_2026_7_14.html      # 示例书签文件
│   ├── bookmarks_2026_7_14.png       # 原始书签截图
│   ├── bookmarks_beautified.html     # 生成的导航页
│   ├── bookmarks_beautified.png      # 导航页截图
│   ├── bookmarks_restored.html       # 还原后的书签文件
│   ├── convert_bookmarks.py          # 书签 -> 导航页
│   ├── restore_bookmarks.py          # 导航页 -> 书签
│   ├── bookmarks-to-nav.bat          # Windows 一键转换
│   └── nav-to-bookmarks.bat          # Windows 一键还原
├── README.md                         # 项目说明（英文）
└── README.zh-CN.md                   # 项目说明（中文）
```

---

## 工作原理

### 转换流程

```
浏览器导出的书签 (Netscape HTML)
              |
    解析 <DL><DT> 标签树
    (支持无限层嵌套)
              |
    构建文件夹/书签数据结构
              |
    生成单文件 HTML
    (内嵌 CSS + JS，零外部依赖)
```

### 还原流程

```
精美的 HTML 导航页
              |
    解析 .panel / .card 结构
              |
    重建文件夹嵌套层级
              |
    输出标准 Netscape 书签 HTML
    (可导入 Chrome / Edge / Firefox / Safari)
```

---

## 设计风格

| | 浅色 | 深色 |
|---|---|---|
| 背景 | `#faf8f5` 暖色纸质 | `#151516` 碳黑色 |
| 侧栏 | `#f2eee6` 沙色米白 | `#1d1d1f` 墨黑色 |
| 高亮 | `#c2593f` 陶土色 | `#e07a5f` 柔和橙色 |
| 字体 | Inter + Fira Mono | Inter + Fira Mono |

---

## 使用技巧

- **自动识别** — 脚本会自动查找最新的 `bookmarks_*.html` 文件，无需手动指定
- **多次导出** — 每次重新导出后直接运行即可更新导航页
- **离线使用** — 生成的导航页为静态单 HTML 文件，完全离线可用（初始字体加载除外）
- **自定义配色** — 修改 `convert_bookmarks.py` 中的 CSS 变量即可自定义

---

## 兼容性

| 浏览器 | 是否支持 |
|:---:|:---:|
| Chrome | 支持 |
| Edge | 支持 |
| Firefox | 支持 |
| Safari | 支持 |
| Brave | 支持 |

| 运行环境 | 是否支持 |
|:---:|:---:|
| Python 3.6+ | 支持 |
| Windows | 支持 |
| macOS | 支持 |
| Linux | 支持 |

---

## 许可协议

MIT 许可证 — 随意使用、修改和分发。

---

> 如果这个项目对你有帮助，欢迎点个 Star！
