// Serves the two pages, only to this computer.
const http = require('http'), fs = require('fs'), path = require('path');
const pages = { '/': 'index.html', '/rasengan/': 'rasengan/index.html' };
http.createServer((req, res) => {
  const url = req.url.split('?')[0];
  if (url === '/rasengan') { res.writeHead(302, { Location: '/rasengan/' }); return res.end(); }
  if (!pages[url]) { res.writeHead(404); return res.end('Not found'); }
  res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
  fs.createReadStream(path.join(__dirname, pages[url])).pipe(res);
}).listen(8127, '127.0.0.1', () => console.log('Open http://localhost:8127 or http://localhost:8127/rasengan/'));
