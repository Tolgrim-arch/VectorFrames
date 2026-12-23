// Une src/ en una sola página: node build.js  ->  dist/index.html
const fs = require('fs'), path = require('path');
const read = f => fs.readFileSync(path.join(__dirname, 'src', f), 'utf8');
const html = read('app.html')
  .replace('/*BODY*/', () => read('body.js'))
  .replace('/*APP*/', () => read('app.js'));
fs.mkdirSync(path.join(__dirname, 'dist'), { recursive: true });
fs.writeFileSync(path.join(__dirname, 'dist', 'index.html'), html);
