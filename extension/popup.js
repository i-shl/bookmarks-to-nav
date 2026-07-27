// popup.js - 扩展弹窗逻辑

document.addEventListener('DOMContentLoaded', function () {
  var statusEl = document.getElementById('status');

  function showStatus(html) {
    if (statusEl) statusEl.innerHTML = html;
  }

  // 加载并显示当前书签状态
  function refreshStatus() {
    if (typeof chrome === 'undefined' || !chrome.storage || !chrome.storage.local) {
      showStatus('环境不可用');
      return;
    }
    chrome.storage.local.get(Store.KEYS.BOOKMARKS, function (result) {
      var data = result && result[Store.KEYS.BOOKMARKS];
      if (data && data.tree && data.tree.length) {
        var total = countTotal(data.tree);
        var folders = countFolders(data.tree);
        var savedAt = data.savedAt ? new Date(data.savedAt).toLocaleString() : '';
        showStatus('已导入 <span class="count">' + total + '</span> 个书签 · ' + folders + ' 个文件夹' +
          (savedAt ? '<br>更新于 ' + savedAt : ''));
      } else {
        showStatus('尚未导入书签，点击下方按钮导入');
      }
    });
  }

  function countTotal(items) {
    var c = 0;
    for (var i = 0; i < items.length; i++) {
      if (items[i].type === 'link') c++;
      else if (items[i].type === 'folder') c += countTotal(items[i].children);
    }
    return c;
  }

  function countFolders(items) {
    var c = 0;
    for (var i = 0; i < items.length; i++) {
      if (items[i].type === 'folder') { c++; c += countFolders(items[i].children); }
    }
    return c;
  }

  // 打开新标签页
  var openBtn = document.getElementById('openNewTab');
  if (openBtn) {
    openBtn.addEventListener('click', function () {
      if (chrome.tabs) chrome.tabs.create({});
      window.close();
    });
  }

  // 从浏览器读取
  var importBrowserBtn = document.getElementById('importBrowser');
  if (importBrowserBtn) {
    importBrowserBtn.addEventListener('click', function () {
      if (!chrome.bookmarks) {
        showStatus('环境不支持书签 API');
        return;
      }
      importBrowserBtn.disabled = true;
      importBrowserBtn.textContent = '读取中...';
      chrome.bookmarks.getTree(function (bmTree) {
        if (chrome.runtime.lastError) {
          showStatus('读取失败：' + chrome.runtime.lastError.message);
          importBrowserBtn.disabled = false;
          importBrowserBtn.textContent = '📥 从浏览器读取书签';
          return;
        }
        var roots = (bmTree[0] && bmTree[0].children) ? bmTree[0].children : [];
        var myTree = apiToTree(roots);
        chrome.storage.local.set({ bookmarks_tree: { tree: myTree, savedAt: Date.now() } }, function () {
          refreshStatus();
          importBrowserBtn.disabled = false;
          importBrowserBtn.textContent = '📥 从浏览器读取书签';
        });
      });
    });
  }

  // 上传 HTML
  var htmlFileInput = document.getElementById('htmlFile');
  if (htmlFileInput) {
    htmlFileInput.addEventListener('change', function (e) {
      var file = e.target.files && e.target.files[0];
      if (!file) return;
      var reader = new FileReader();
      reader.onload = function (ev) {
        try {
          var parsed = BookmarkParser.parse(ev.target.result);
          if (!parsed.length) {
            showStatus('未在文件中找到书签数据');
            return;
          }
          chrome.storage.local.set({ bookmarks_tree: { tree: parsed, savedAt: Date.now() } }, function () {
            refreshStatus();
            showStatus('导入成功！共 <span class="count">' + countTotal(parsed) + '</span> 个书签');
          });
        } catch (err) {
          showStatus('解析失败：' + err.message);
        }
      };
      reader.readAsText(file, 'utf-8');
      e.target.value = '';
    });
  }

  // URL → favicon
  function faviconFor(url) {
    try {
      var domain = new URL(url).hostname.replace(/^www\./, '');
      return domain ? 'https://www.google.com/s2/favicons?domain=' + encodeURIComponent(domain) + '&sz=64' : '';
    } catch (e) { return ''; }
  }

  function apiToTree(nodes) {
    var result = [];
    if (!nodes) return result;
    for (var i = 0; i < nodes.length; i++) {
      var n = nodes[i];
      if (n.url) {
        result.push({ type: 'link', name: n.title || n.url, url: n.url, icon: faviconFor(n.url) });
      } else if (n.children) {
        if (!n.title && n.children.length) {
          var sub = apiToTree(n.children);
          for (var k = 0; k < sub.length; k++) result.push(sub[k]);
        } else {
          result.push({ type: 'folder', name: n.title || '未命名文件夹', children: apiToTree(n.children) });
        }
      }
    }
    return result;
  }

  refreshStatus();
});
