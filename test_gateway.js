const http = require('http');

const data = JSON.stringify({
    prompt: 'Say hello in 1 word',
    model: 'openclaw',
    stream: false
});

const options = {
    hostname: 'localhost',
    port: 3002,
    path: '/api/generate',
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
        'Content-Length': data.length
    }
};

const req = http.request(options, res => {
    let body = '';
    console.log(`statusCode: ${res.statusCode}`);
    res.on('data', d => {
        body += d;
    });
    res.on('end', () => {
        console.log(body);
    });
});

req.on('error', error => {
    console.error(error);
});

req.write(data);
req.end();
