const http = require('http');

const data = JSON.stringify({
    messages: [{ role: 'user', content: 'Say hello in 1 word' }],
    model: 'openclaw',
    stream: false
});

const options = {
    hostname: '127.0.0.1',
    port: 18789,
    path: '/v1/chat/completions',
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer 9ad25e9b6ff7f48b8af97312b96748603666133ed48eb6d2',
        'Content-Length': data.length
    }
};

const req = http.request(options, res => {
    console.log(`statusCode: ${res.statusCode}`);
    res.on('data', d => {
        process.stdout.write(d);
    });
});

req.on('error', error => {
    console.error(error);
});

req.write(data);
req.end();
