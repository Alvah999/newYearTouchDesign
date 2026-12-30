// Serves only preview.html, only to this computer.
const http = require('http'), fs = require('fs'), path = require('path');
http.createServer((req, res) => {
  res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
  fs.createReadStream(path.join(__dirname, 'preview.html')).pipe(res);
}).listen(8127, '127.0.0.1', () => console.log('Open http://localhost:8127'));
