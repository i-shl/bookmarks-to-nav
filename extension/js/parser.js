// parser.js - 解析浏览器导出的 Netscape 书签 HTML 文件
// 移植自项目根目录的 convert_bookmarks.py，使用相同的解析逻辑以保证一致性

var BookmarkParser = (function () {

  // 移除 HTML 注释（跨行）
  function removeComments(raw) {
    return raw.replace(/<!--[\s\S]*?-->/g, '');
  }

  // 标准化换行 + 去除空白行 + trim
  function toLines(raw) {
    raw = raw.replace(/\r\n/g, '\n').replace(/\r/g, '\n');
    var lines = raw.split('\n');
    var result = [];
    for (var i = 0; i < lines.length; i++) {
      var l = lines[i].trim();
      if (l) result.push(l);
    }
    return result;
  }

  // 从 lines[start]（即 <DL><p>）开始解析，返回 { items, endIndex }
  // items: [{ type:'link'|'folder', name, url?, icon?, children? }]
  function parseDL(lines, start) {
    var items = [];
    var i = start + 1;
    var len = lines.length;
    while (i < len) {
      var ln = lines[i];

      // 遇到 </DL> 结束
      if (/<\/DL/i.test(ln)) {
        return { items: items, endIndex: i };
      }

      // <A HREF="...">name</A>
      var m_a = ln.match(/<A\s+HREF="([^"]*)"[^>]*>([\s\S]*?)<\/A>/i);
      if (m_a) {
        var url = m_a[1];
        var name = decodeEntities(m_a[2]);
        var icon = '';
        var ic = ln.match(/ICON="([^"]*)"/i);
        if (ic) icon = ic[1];
        items.push({ type: 'link', name: name, url: url, icon: icon });
        i++;
        continue;
      }

      // <H3>folder name</H3>，紧随其后应有 <DL><p>
      var m_h3 = ln.match(/<H3[^>]*>([\s\S]*?)<\/H3>/i);
      if (m_h3) {
        var fname = decodeEntities(m_h3[1]);
        var dlIdx = -1;
        for (var j = i + 1; j < len; j++) {
          if (/<DL/i.test(lines[j])) {
            dlIdx = j;
            break;
          }
        }
        if (dlIdx !== -1) {
          var r = parseDL(lines, dlIdx);
          items.push({ type: 'folder', name: fname, children: r.items });
          i = r.endIndex + 1;
          continue;
        }
      }
      i++;
    }
    return { items: items, endIndex: i };
  }

  // HTML 实体解码（纯字符串实现，不依赖 document，浏览器/Node 通用）
  var NAMED_ENTITIES = {
    '&amp;': '&', '&lt;': '<', '&gt;': '>', '&quot;': '"',
    '&apos;': "'", '&#39;': "'", '&nbsp;': ' '
  };
  function decodeEntities(s) {
    if (!s) return '';
    return s.replace(/&(?:amp|lt|gt|quot|apos|nbsp|#39|#(\d+)|#x([0-9a-fA-F]+));/g, function (m, dec, hex) {
      if (dec) return String.fromCharCode(parseInt(dec, 10));
      if (hex) return String.fromCharCode(parseInt(hex, 16));
      return NAMED_ENTITIES[m] != null ? NAMED_ENTITIES[m] : m;
    });
  }

  // 解析整个 HTML 字符串，返回根文件夹数组（书签栏 / 其他书签）
  function parse(raw) {
    raw = removeComments(raw);
    var lines = toLines(raw);

    // 查找根 <DL>（排除 H1/TITLE 行内的）
    var rootDL = -1;
    for (var idx = 0; idx < lines.length; idx++) {
      var ln = lines[idx];
      if (/<DL/i.test(ln) && !/H1/i.test(ln) && !/TITLE/i.test(ln)) {
        rootDL = idx;
        break;
      }
    }
    if (rootDL === -1) return [];
    var r = parseDL(lines, rootDL);
    return r.items;
  }

  return { parse: parse };
})();
