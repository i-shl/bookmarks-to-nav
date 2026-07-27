// storage.js - chrome.storage.local 封装，持久化书签数据与用户偏好

var Store = (function () {

  var KEYS = {
    BOOKMARKS: 'bookmarks_tree',
    THEME: 'pref_theme',
    ENGINE: 'pref_search_engine',
    IMPORTED_AT: 'imported_at'
  };

  function get(key) {
    return new Promise(function (resolve) {
      if (typeof chrome === 'undefined' || !chrome.storage || !chrome.storage.local) {
        resolve(null);
        return;
      }
      chrome.storage.local.get(key, function (result) {
        resolve(result ? result[key] : null);
      });
    });
  }

  function set(key, value) {
    return new Promise(function (resolve) {
      if (typeof chrome === 'undefined' || !chrome.storage || !chrome.storage.local) {
        resolve();
        return;
      }
      var obj = {};
      obj[key] = value;
      chrome.storage.local.set(obj, function () { resolve(); });
    });
  }

  function remove(key) {
    return new Promise(function (resolve) {
      if (typeof chrome === 'undefined' || !chrome.storage || !chrome.storage.local) {
        resolve();
        return;
      }
      chrome.storage.local.remove(key, function () { resolve(); });
    });
  }

  // 书签树
  function saveBookmarks(tree) {
    return set(KEYS.BOOKMARKS, {
      tree: tree,
      savedAt: Date.now()
    });
  }

  function loadBookmarks() {
    return get(KEYS.BOOKMARKS).then(function (data) {
      return data && data.tree ? data.tree : null;
    });
  }

  function clearBookmarks() {
    return remove(KEYS.BOOKMARKS);
  }

  // 主题
  function saveTheme(theme) { return set(KEYS.THEME, theme); }
  function loadTheme() { return get(KEYS.THEME); }

  // 搜索引擎
  function saveEngine(engine) { return set(KEYS.ENGINE, engine); }
  function loadEngine() { return get(KEYS.ENGINE); }

  return {
    KEYS: KEYS,
    saveBookmarks: saveBookmarks,
    loadBookmarks: loadBookmarks,
    clearBookmarks: clearBookmarks,
    saveTheme: saveTheme,
    loadTheme: loadTheme,
    saveEngine: saveEngine,
    loadEngine: loadEngine
  };
})();
