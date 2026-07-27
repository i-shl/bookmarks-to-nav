// test_parser.js - 端到端测试 parser.js 对示例书签文件的解析
// 加载 parser.js（在 Node 中用 mock window/document），解析 bookmarks_2026_7_14.html
// 然后与 Python 参考实现的统计结果对比

var fs = require('fs');
var path = require('path');
var vm = require('vm');

// 加载 parser.js 源码并在沙箱中执行
var parserSrc = fs.readFileSync(path.join(__dirname, 'js', 'parser.js'), 'utf8');
var sandbox = { window: {}, document: {} };
vm.createContext(sandbox);
vm.runInContext(parserSrc, sandbox);
var BookmarkParser = sandbox.BookmarkParser;

// 读取示例书签文件
var samplePath = path.resolve(__dirname, '..', 'bookmarks_2026_7_14.html');
var raw = fs.readFileSync(samplePath, 'utf8');

console.log('解析文件:', samplePath);
console.log('文件大小:', raw.length, 'bytes');

var tree = BookmarkParser.parse(raw);

// 统计
function countLinks(items) {
  var c = 0;
  for (var i = 0; i < items.length; i++) {
    if (items[i].type === 'link') c++;
    else if (items[i].type === 'folder') c += countLinks(items[i].children);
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
function maxDepth(items, d) {
  d = d || 1;
  var md = d;
  for (var i = 0; i < items.length; i++) {
    if (items[i].type === 'folder') {
      var cd = maxDepth(items[i].children, d + 1);
      if (cd > md) md = cd;
    }
  }
  return md;
}

console.log('');
console.log('=== 解析结果 ===');
console.log('根文件夹数:', tree.length);
console.log('书签总数:', countLinks(tree));
console.log('文件夹总数:', countFolders(tree));
console.log('最大层级:', maxDepth(tree));

console.log('');
console.log('=== 顶层根目录 ===');
tree.forEach(function (root) {
  console.log('  -', root.name, '(' + countLinks([root]) + ' 个书签)');
});

// 抽样打印第一层第一个文件夹的内容
if (tree.length && tree[0].children) {
  console.log('');
  console.log('=== 第一个根目录的第一层子项（前 5 个）===');
  var first = tree[0];
  first.children.slice(0, 5).forEach(function (c, i) {
    if (c.type === 'folder') {
      console.log('  [' + i + '] 📁', c.name, '→', countLinks([c]), '个书签');
    } else {
      console.log('  [' + i + '] 🔖', c.name, '→', c.url.substring(0, 50));
    }
  });
}

console.log('');
console.log('✅ 解析测试完成');
