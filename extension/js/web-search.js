// web-search.js - 网页搜索框 + 搜索引擎下拉切换
// 支持 Google / Bing / DuckDuckGo / Baidu / Brave

var WebSearch = (function () {

  var ENGINES = {
    google:      { name: 'Google',      url: 'https://www.google.com/search?q=' },
    bing:        { name: 'Bing',        url: 'https://www.bing.com/search?q=' },
    duckduckgo:  { name: 'DuckDuckGo',  url: 'https://duckduckgo.com/?q=' },
    baidu:       { name: 'Baidu',       url: 'https://www.baidu.com/s?wd=' },
    brave:       { name: 'Brave',       url: 'https://search.brave.com/search?q=' }
  };

  var DEFAULT_ENGINE = 'google';

  var selectEl, inputEl, btnEl;

  function getCurrentEngine() {
    return selectEl ? selectEl.value : DEFAULT_ENGINE;
  }

  function performSearch() {
    var query = (inputEl.value || '').trim();
    if (!query) return;
    var engine = ENGINES[getCurrentEngine()] || ENGINES[DEFAULT_ENGINE];
    // 使用 encodeURIComponent 处理查询参数
    var targetUrl = engine.url + encodeURIComponent(query);
    // 在新标签页打开搜索结果
    if (typeof chrome !== 'undefined' && chrome.tabs) {
      chrome.tabs.create({ url: targetUrl });
    } else {
      window.open(targetUrl, '_blank');
    }
  }

  function updatePlaceholder() {
    if (!inputEl || !selectEl) return;
    var engine = ENGINES[selectEl.value] || ENGINES[DEFAULT_ENGINE];
    inputEl.setAttribute('placeholder', '使用 ' + engine.name + ' 搜索网页...');
  }

  // 初始化，传入已选中的搜索引擎
  function init(savedEngine) {
    selectEl = document.getElementById('searchEngineSelect');
    inputEl = document.getElementById('webSearchInput');
    btnEl = document.getElementById('webSearchBtn');

    if (!selectEl || !inputEl || !btnEl) return;

    var initial = savedEngine && ENGINES[savedEngine] ? savedEngine : DEFAULT_ENGINE;
    selectEl.value = initial;
    updatePlaceholder();

    // 下拉切换：保存偏好 + 更新 placeholder
    selectEl.addEventListener('change', function () {
      updatePlaceholder();
      if (typeof Store !== 'undefined') {
        Store.saveEngine(selectEl.value);
      }
      inputEl.focus();
    });

    // 回车搜索
    inputEl.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.keyCode === 13) {
        e.preventDefault();
        performSearch();
      }
    });

    // 按钮点击
    btnEl.addEventListener('click', function () {
      performSearch();
    });
  }

  return {
    init: init,
    performSearch: performSearch,
    ENGINES: ENGINES
  };
})();
