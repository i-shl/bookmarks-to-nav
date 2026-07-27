// newtab.js - 主逻辑：渲染目录树/卡片、书签搜索、暗黑模式、导入弹窗
// 移植自项目根目录的 convert_bookmarks.py（颜色/图标/卡片/目录树逻辑保持一致）

var App = (function () {

  var tree = [];           // 当前书签树
  var folderCounter = 0;   // 文件夹 ID 计数
  var totalLinks = 0;      // 书签总数

  // ===== 工具函数 =====

  // 字符串哈希（替代 Python 的 MD5，用于生成稳定颜色）
  function hashString(str) {
    if (!str) return 0;
    var hash = 5381;
    for (var i = 0; i < str.length; i++) {
      hash = ((hash << 5) + hash) + str.charCodeAt(i);
      hash = hash & hash; // 转 32 位整数
    }
    return Math.abs(hash);
  }

  // 根据名称生成 HSL 颜色（与 Python 版本效果一致）
  function getColorForName(name) {
    var h = hashString(name) % 360;
    return 'hsl(' + h + ', 65%, 40%)';
  }

  // 获取首字母（支持中英文，去除符号）
  function getFirstLetter(name) {
    if (!name) return '?';
    var cleaned = name.replace(/[^\w\s\u4e00-\u9fa5]/g, '').trim();
    if (!cleaned) return name[0].toUpperCase();
    return cleaned[0].toUpperCase();
  }

  // 从 URL 提取域名（去除 www.）
  function getDomain(url) {
    if (!url) return '';
    try {
      var parsed = new URL(url);
      return parsed.hostname.replace(/^www\./, '');
    } catch (e) {
      return '';
    }
  }

  // 为 chrome.bookmarks API 的书签生成 favicon URL
  function faviconFor(url) {
    var domain = getDomain(url);
    if (!domain) return '';
    return 'https://www.google.com/s2/favicons?domain=' + encodeURIComponent(domain) + '&sz=64';
  }

  // HTML 转义
  function escapeHtml(s) {
    if (s == null) return '';
    return String(s)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;');
  }

  // 属性转义
  function escapeAttr(s) {
    if (s == null) return '';
    return escapeHtml(s).replace(/"/g, '&quot;');
  }

  // 生成图标 HTML（favicon + 彩色首字母回退）
  function getIconHtml(link) {
    var name = link.name || '';
    var color = getColorForName(name);
    var letter = getFirstLetter(name);
    var icon = link.icon || '';

    if (icon) {
      return '<div class="ci-wrapper">' +
        '<img class="ci" src="' + escapeAttr(icon) + '" alt="" ' +
        'onerror="this.style.display=\'none\';this.nextElementSibling.style.display=\'flex\';">' +
        '<div class="ci-fallback" style="background-color:' + color + '">' + letter + '</div>' +
        '</div>';
    }
    return '<div class="ci-wrapper">' +
      '<div class="ci-fallback" style="display:flex;background-color:' + color + '">' + letter + '</div>' +
      '</div>';
  }

  // 递归统计文件夹下所有书签数
  function countAllLinks(folder) {
    var count = 0;
    if (!folder.children) return 0;
    for (var i = 0; i < folder.children.length; i++) {
      var c = folder.children[i];
      if (c.type === 'link') count++;
      else if (c.type === 'folder') count += countAllLinks(c);
    }
    return count;
  }

  // 递归统计总数
  function countTotalLinks(items) {
    var count = 0;
    for (var i = 0; i < items.length; i++) {
      if (items[i].type === 'link') count++;
      else if (items[i].type === 'folder') count += countTotalLinks(items[i].children);
    }
    return count;
  }

  // 递归统计文件夹数
  function countFolders(items) {
    var count = 0;
    for (var i = 0; i < items.length; i++) {
      if (items[i].type === 'folder') {
        count++;
        count += countFolders(items[i].children);
      }
    }
    return count;
  }

  // 为所有文件夹分配 ID（与 Python 版本一致）
  function assignIds(items) {
    for (var i = 0; i < items.length; i++) {
      if (items[i].type === 'folder') {
        folderCounter++;
        items[i].fid = folderCounter;
        assignIds(items[i].children);
      }
    }
  }

  // 构建目录树 HTML + 面板 HTML（对应 Python 的 build2）
  function build(items, trail) {
    var sb = '';
    var pn = '';
    for (var i = 0; i < items.length; i++) {
      var it = items[i];
      if (it.type !== 'folder') continue;

      var fid = it.fid;
      var childResult = build(it.children, trail.concat([it.name]));
      var hasChild = false;
      for (var k = 0; k < it.children.length; k++) {
        if (it.children[k].type === 'folder') { hasChild = true; break; }
      }

      // 目录树节点
      sb += '<div class="tn">' +
        '<div class="tr" data-id="' + fid + '">' +
        '<span class="ar">' + (hasChild ? '▸' : '') + '</span>' +
        '<span class="fi">📁</span>' +
        '<span class="fn">' + escapeHtml(it.name) + '</span>' +
        '</div>' +
        '<div class="tc">' + childResult.sb + '</div>' +
        '</div>';

      // 卡片列表
      var cards = '';
      for (var j = 0; j < it.children.length; j++) {
        var lk = it.children[j];
        if (lk.type !== 'link') continue;
        var domain = getDomain(lk.url);
        var iconHtml = getIconHtml(lk);
        var safeName = escapeAttr(lk.name);
        cards += '<a class="card" href="' + escapeAttr(lk.url) + '" target="_blank" rel="noopener">' +
          iconHtml +
          '<div class="card-info">' +
          '<span class="ct" title="' + safeName + '">' + escapeHtml(lk.name) + '</span>' +
          '<span class="cd">' + escapeHtml(domain) + '</span>' +
          '</div></a>';
      }

      var crumb = trail.concat([it.name]).join(' / ');
      var count = countAllLinks(it);
      pn += '<section class="panel" data-id="' + fid + '" data-path="' + escapeAttr(crumb) + '">' +
        '<div class="panel-header">' +
        '<h2>' + escapeHtml(it.name) + '</h2>' +
        '<span class="search-count">共 ' + count + ' 个书签</span>' +
        '</div>' +
        '<div class="grid">' + cards + '</div>' +
        '</section>';
      pn += childResult.pn;
    }
    return { sb: sb, pn: pn };
  }

  // ===== 渲染 =====
  function render() {
    var treeEl = document.getElementById('tree');
    var panelsEl = document.getElementById('panels');
    var searchInput = document.getElementById('searchInput');

    if (!tree.length) {
      treeEl.innerHTML = '<div class="empty-hint">' +
        '<div class="big">📚</div>' +
        '<p>还没有书签</p>' +
        '<button class="import-btn" id="emptyImportBtn">导入书签</button>' +
        '</div>';
      panelsEl.innerHTML = '';
      var welcome = document.getElementById('welcome');
      if (welcome) welcome.style.display = 'flex';
      bindImportTriggers();
      return;
    }

    folderCounter = 0;
    assignIds(tree);
    totalLinks = countTotalLinks(tree);

    var result = build(tree, []);
    treeEl.innerHTML = result.sb;
    panelsEl.innerHTML = result.pn;

    if (searchInput) {
      searchInput.setAttribute('placeholder', '搜索 ' + totalLinks + ' 个书签...');
    }

    var welcomeStats = document.getElementById('welcomeStats');
    if (welcomeStats) {
      welcomeStats.textContent = '共收录 ' + totalLinks + ' 个书签 · ' + countFolders(tree) + ' 个文件夹';
    }

    bindTreeEvents();
    collectBookmarks();

    // 默认选中第一个文件夹
    var firstFolder = null;
    for (var i = 0; i < tree.length; i++) {
      if (tree[i].type === 'folder') { firstFolder = tree[i]; break; }
    }
    if (firstFolder) {
      select(firstFolder.fid);
    } else {
      var welcome = document.getElementById('welcome');
      if (welcome) welcome.style.display = 'flex';
    }
  }

  // ===== 文件夹切换 =====
  function select(id) {
    var searchInput = document.getElementById('searchInput');
    if (searchInput && searchInput.value !== '') {
      searchInput.value = '';
      doSearch();
    }

    var panels = document.querySelectorAll('.panel');
    for (var i = 0; i < panels.length; i++) panels[i].classList.remove('active');
    var trs = document.querySelectorAll('.tr');
    for (var j = 0; j < trs.length; j++) trs[j].classList.remove('active');

    var panel = document.querySelector('.panel[data-id="' + id + '"]');
    var tr = document.querySelector('.tr[data-id="' + id + '"]');
    if (panel) panel.classList.add('active');
    if (tr) {
      tr.classList.add('active');
      ensureVisible(tr);
    }

    var welcome = document.getElementById('welcome');
    var crumbsText = document.getElementById('crumbsText');
    if (panel) {
      if (welcome) welcome.style.display = 'none';
      if (crumbsText) crumbsText.innerHTML = '<span>当前目录：</span>' + panel.getAttribute('data-path');
    } else {
      if (welcome) welcome.style.display = 'flex';
      if (crumbsText) crumbsText.textContent = '我的书签';
    }

    if (window.innerWidth <= 768) closeSidebar();
  }

  function ensureVisible(tr) {
    var p = tr.parentElement;
    while (p && p.classList) {
      if (p.classList.contains('tn')) p.classList.add('expanded');
      p = p.parentElement;
    }
    tr.scrollIntoView({ block: 'nearest' });
  }

  // ===== 目录树事件 =====
  function bindTreeEvents() {
    var trs = document.querySelectorAll('.tr');
    for (var i = 0; i < trs.length; i++) {
      trs[i].addEventListener('click', function (e) {
        var isArrow = e.target.classList.contains('ar');
        var trEl = e.currentTarget;
        if (isArrow) {
          e.stopPropagation();
          trEl.parentElement.classList.toggle('expanded');
          return;
        }
        select(trEl.getAttribute('data-id'));
        trEl.parentElement.classList.add('expanded');
      });
    }
  }

  // ===== 书签搜索 =====
  var bookmarks = [];
  var activeBeforeSearch = null;

  function collectBookmarks() {
    bookmarks = [];
    var cards = document.querySelectorAll('.panel[data-id] .card');
    cards.forEach(function (card) {
      var url = card.getAttribute('href');
      var ct = card.querySelector('.ct');
      var cd = card.querySelector('.cd');
      var ci = card.querySelector('.ci-wrapper');
      var panel = card.closest('.panel');
      bookmarks.push({
        url: url,
        name: ct ? ct.textContent : '',
        domain: cd ? cd.textContent : '',
        iconHtml: ci ? ci.innerHTML : '',
        panelId: panel ? panel.getAttribute('data-id') : null
      });
    });
  }

  function doSearch() {
    var searchInput = document.getElementById('searchInput');
    var clearSearch = document.getElementById('clearSearch');
    var searchPanel = document.getElementById('searchPanel');
    var searchGrid = document.getElementById('searchGrid');
    var searchCount = document.getElementById('searchCount');
    var welcome = document.getElementById('welcome');
    var crumbsText = document.getElementById('crumbsText');

    var query = (searchInput.value || '').trim().toLowerCase();
    if (query === '') {
      if (clearSearch) clearSearch.style.display = 'none';
      if (searchPanel) searchPanel.classList.remove('active');
      if (activeBeforeSearch) {
        select(activeBeforeSearch);
      } else {
        var panels = document.querySelectorAll('.panel');
        for (var i = 0; i < panels.length; i++) panels[i].classList.remove('active');
        var trs = document.querySelectorAll('.tr');
        for (var j = 0; j < trs.length; j++) trs[j].classList.remove('active');
        if (welcome) welcome.style.display = 'flex';
        if (crumbsText) crumbsText.textContent = '我的书签';
      }
      return;
    }

    if (clearSearch) clearSearch.style.display = 'flex';
    var activePanel = document.querySelector('.panel.active:not(#searchPanel)');
    if (activePanel) activeBeforeSearch = activePanel.getAttribute('data-id');

    var allPanels = document.querySelectorAll('.panel');
    for (var k = 0; k < allPanels.length; k++) allPanels[k].classList.remove('active');
    if (welcome) welcome.style.display = 'none';

    var results = bookmarks.filter(function (b) {
      return b.name.toLowerCase().indexOf(query) !== -1 ||
        b.domain.toLowerCase().indexOf(query) !== -1 ||
        b.url.toLowerCase().indexOf(query) !== -1;
    });

    if (searchGrid) {
      searchGrid.innerHTML = '';
      if (results.length === 0) {
        searchGrid.innerHTML = '<div class="no-results" style="grid-column:1/-1;text-align:center;padding:40px;color:var(--text-muted);font-size:14px">未找到匹配的书签</div>';
        if (searchCount) searchCount.textContent = '共找到 0 个结果';
      } else {
        results.forEach(function (b) {
          var card = document.createElement('a');
          card.className = 'card';
          card.href = b.url;
          card.target = '_blank';
          card.rel = 'noopener';
          card.innerHTML = '<div class="ci-wrapper">' + b.iconHtml + '</div>' +
            '<div class="card-info">' +
            '<span class="ct" title="' + b.name.replace(/"/g, '&quot;') + '">' + escapeHtml(b.name) + '</span>' +
            '<span class="cd">' + escapeHtml(b.domain) + '</span>' +
            '</div>';
          searchGrid.appendChild(card);
        });
        if (searchCount) searchCount.textContent = '共找到 ' + results.length + ' 个结果';
      }
    }
    if (crumbsText) crumbsText.innerHTML = '<span>搜索结果：</span>"' + escapeHtml(query) + '"';
    if (searchPanel) searchPanel.classList.add('active');
  }

  // ===== 主题切换 =====
  function setTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    var themeToggle = document.getElementById('themeToggle');
    if (themeToggle) {
      themeToggle.textContent = theme === 'dark' ? '☀️' : '🌙';
      themeToggle.title = theme === 'dark' ? '切换至亮色模式' : '切换至暗黑模式';
    }
    if (typeof Store !== 'undefined') Store.saveTheme(theme);
  }

  // ===== 移动端侧栏 =====
  function openSidebar() {
    var sidebar = document.getElementById('sidebar');
    var overlay = document.getElementById('overlay');
    if (sidebar) sidebar.classList.add('open');
    if (overlay) overlay.classList.add('show');
  }
  function closeSidebar() {
    var sidebar = document.getElementById('sidebar');
    var overlay = document.getElementById('overlay');
    if (sidebar) sidebar.classList.remove('open');
    if (overlay) overlay.classList.remove('show');
  }

  // ===== 导入弹窗 =====
  function openImportModal() {
    var modal = document.getElementById('importModal');
    if (modal) modal.classList.add('show');
  }
  function closeImportModal() {
    var modal = document.getElementById('importModal');
    if (modal) modal.classList.remove('show');
  }

  function showStatus(msg, type) {
    var status = document.getElementById('importStatus');
    if (!status) return;
    status.textContent = msg;
    status.className = 'import-status' + (type ? ' ' + type : '');
  }

  // ===== 导入方式1：HTML 文件上传 =====
  function handleFileUpload(file) {
    if (!file) return;
    showStatus('正在解析 ' + file.name + ' ...', '');
    var reader = new FileReader();
    reader.onload = function (e) {
      try {
        var raw = e.target.result;
        var parsed = BookmarkParser.parse(raw);
        if (!parsed.length) {
          showStatus('未在文件中找到书签数据', 'error');
          return;
        }
        setBookmarks(parsed, '从 HTML 文件导入');
        var total = countTotalLinks(parsed);
        showStatus('导入成功！共 ' + total + ' 个书签', 'success');
        setTimeout(closeImportModal, 800);
      } catch (err) {
        showStatus('解析失败：' + err.message, 'error');
      }
    };
    reader.onerror = function () {
      showStatus('文件读取失败', 'error');
    };
    reader.readAsText(file, 'utf-8');
  }

  // ===== 导入方式2：chrome.bookmarks API =====
  function bookmarksApiToTree(nodes) {
    var result = [];
    if (!nodes) return result;
    for (var i = 0; i < nodes.length; i++) {
      var n = nodes[i];
      if (n.url) {
        result.push({
          type: 'link',
          name: n.title || n.url,
          url: n.url,
          icon: faviconFor(n.url)
        });
      } else if (n.children) {
        // 跳过空标题的根节点，直接展开其 children
        if (!n.title && n.children.length) {
          var sub = bookmarksApiToTree(n.children);
          for (var k = 0; k < sub.length; k++) result.push(sub[k]);
        } else {
          result.push({
            type: 'folder',
            name: n.title || '未命名文件夹',
            children: bookmarksApiToTree(n.children)
          });
        }
      }
    }
    return result;
  }

  function importFromBrowser() {
    if (typeof chrome === 'undefined' || !chrome.bookmarks) {
      showStatus('当前环境不支持书签 API', 'error');
      return;
    }
    showStatus('正在读取浏览器书签...', '');
    chrome.bookmarks.getTree(function (bmTree) {
      if (chrome.runtime.lastError) {
        showStatus('读取失败：' + chrome.runtime.lastError.message, 'error');
        return;
      }
      try {
        var roots = (bmTree[0] && bmTree[0].children) ? bmTree[0].children : [];
        var myTree = bookmarksApiToTree(roots);
        if (!myTree.length) {
          showStatus('浏览器中没有书签', 'error');
          return;
        }
        setBookmarks(myTree, '从浏览器读取');
        var total = countTotalLinks(myTree);
        showStatus('导入成功！共 ' + total + ' 个书签', 'success');
        setTimeout(closeImportModal, 800);
      } catch (err) {
        showStatus('转换失败：' + err.message, 'error');
      }
    });
  }

  // ===== 设置书签数据（统一入口：解析后保存 + 渲染） =====
  function setBookmarks(newTree, source) {
    tree = newTree;
    Store.saveBookmarks(newTree).then(function () {
      console.log('[bookmarks-to-nav] 书签已保存 (' + source + ')');
      render();
    });
  }

  // ===== 绑定导入触发按钮 =====
  function bindImportTriggers() {
    var emptyBtn = document.getElementById('emptyImportBtn');
    var welcomeBtn = document.getElementById('welcomeImportBtn');
    if (emptyBtn) emptyBtn.addEventListener('click', openImportModal);
    if (welcomeBtn) welcomeBtn.addEventListener('click', openImportModal);
  }

  // ===== 初始化 =====
  function init() {
    // 主题
    var themeToggle = document.getElementById('themeToggle');
    Store.loadTheme().then(function (savedTheme) {
      var theme = savedTheme;
      if (!theme) {
        theme = (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) ? 'dark' : 'light';
      }
      setTheme(theme);
    });
    if (themeToggle) {
      themeToggle.addEventListener('click', function () {
        var current = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
        setTheme(current);
      });
    }

    // 移动端侧栏
    var menuBtn = document.getElementById('menuBtn');
    var closeBtn = document.getElementById('closeBtn');
    var overlay = document.getElementById('overlay');
    if (menuBtn) menuBtn.addEventListener('click', openSidebar);
    if (closeBtn) closeBtn.addEventListener('click', closeSidebar);
    if (overlay) overlay.addEventListener('click', closeSidebar);

    // 书签搜索
    var searchInput = document.getElementById('searchInput');
    var clearSearch = document.getElementById('clearSearch');
    if (searchInput) searchInput.addEventListener('input', doSearch);
    if (clearSearch) clearSearch.addEventListener('click', function () {
      if (searchInput) {
        searchInput.value = '';
        doSearch();
        searchInput.focus();
      }
    });

    // 导入弹窗
    var importToggle = document.getElementById('importToggle');
    if (importToggle) importToggle.addEventListener('click', openImportModal);
    var modalClose = document.getElementById('modalClose');
    if (modalClose) modalClose.addEventListener('click', closeImportModal);
    var importModal = document.getElementById('importModal');
    if (importModal) importModal.addEventListener('click', function (e) {
      if (e.target === importModal) closeImportModal();
    });

    var importFromBrowserBtn = document.getElementById('importFromBrowserBtn');
    if (importFromBrowserBtn) importFromBrowserBtn.addEventListener('click', importFromBrowser);

    var htmlFileInput = document.getElementById('htmlFileInput');
    if (htmlFileInput) htmlFileInput.addEventListener('change', function (e) {
      var file = e.target.files && e.target.files[0];
      if (file) handleFileUpload(file);
      e.target.value = ''; // 允许重复选择同一文件
    });

    bindImportTriggers();

    // 网页搜索引擎：加载已保存的选择并初始化
    Store.loadEngine().then(function (savedEngine) {
      WebSearch.init(savedEngine);
    });

    // 加载已保存的书签数据
    Store.loadBookmarks().then(function (savedTree) {
      if (savedTree && savedTree.length) {
        tree = savedTree;
        render();
      } else {
        // 没有保存的书签，触发空状态渲染
        render();
      }
    });
  }

  return {
    init: init,
    render: render,
    select: select,
    setBookmarks: setBookmarks,
    importFromBrowser: importFromBrowser,
    handleFileUpload: handleFileUpload
  };
})();

document.addEventListener('DOMContentLoaded', App.init);
