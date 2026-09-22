const { spawn } = require('child_process');
const path = require('path');

const projectPath = path.resolve(__dirname, '..').replace(/\\/g, '/');
console.log(`Starting TestSprite MCP Client for project: ${projectPath}`);

const apiKey = process.env.API_KEY || process.env.TESTSPRITE_API_KEY;
if (!apiKey) {
  console.error("Error: Please set API_KEY or TESTSPRITE_API_KEY environment variable.");
  process.exit(1);
}

const proc = spawn('npx', ['@testsprite/testsprite-mcp@latest'], {
  env: { ...process.env, API_KEY: apiKey },
  shell: true
});

let reqId = 1;
const pending = new Map();

let buffer = '';
proc.stdout.on('data', data => {
  buffer += data.toString();
  const lines = buffer.split('\n');
  buffer = lines.pop();
  for (const line of lines) {
    if (line.trim()) {
      try {
        const msg = JSON.parse(line);
        if (msg.id && pending.has(msg.id)) {
          const resolve = pending.get(msg.id);
          pending.delete(msg.id);
          resolve(msg);
        } else {
          console.log('[MCP NOTICE]', JSON.stringify(msg));
        }
      } catch (e) {
        console.log('[STDOUT RAW]', line);
      }
    }
  }
});

proc.stderr.on('data', data => console.error('[MCP STDERR]', data.toString()));

function sendRequest(method, params) {
  return new Promise((resolve) => {
    const id = reqId++;
    const req = { jsonrpc: '2.0', id, method, params };
    pending.set(id, resolve);
    proc.stdin.write(JSON.stringify(req) + '\n');
  });
}

async function callTool(name, args) {
  console.log(`\n▶ Calling tool: ${name}...`);
  const resp = await sendRequest('tools/call', { name, arguments: args });
  if (resp.error) {
    console.error(`❌ Tool ${name} error:`, resp.error);
  } else {
    console.log(`✔ Tool ${name} result:`, JSON.stringify(resp.result, null, 2));
  }
  return resp;
}

async function run() {
  // 1. Initialize
  console.log('1. Initializing MCP connection...');
  const initResp = await sendRequest('initialize', {
    protocolVersion: '2024-11-05',
    capabilities: {},
    clientInfo: { name: 'antigravity-testsprite-runner', version: '1.0' }
  });
  console.log('Initialized:', initResp.result?.serverInfo?.name);

  // 2. Bootstrap tests
  console.log('\n2. Bootstrapping testsprite...');
  const bootstrap = await callTool('testsprite_bootstrap_tests', {
    localPort: 8501,
    pathname: '',
    type: 'backend',
    projectPath: projectPath,
    testScope: 'codebase'
  });

  // 3. Generate code summary
  console.log('\n3. Generating code summary...');
  const summary = await callTool('testsprite_generate_code_summary', {
    projectRootPath: projectPath
  });

  // 4. Generate standardized PRD
  console.log('\n4. Generating standardized PRD with TestSprite...');
  const prd = await callTool('testsprite_generate_standardized_prd', {
    projectPath: projectPath
  });

  // 5. Generate backend test plan
  console.log('\n5. Generating test plan...');
  const plan = await callTool('testsprite_generate_backend_test_plan', {
    projectPath: projectPath
  });

  console.log('\nWorkflow step complete. Cleaning up.');
  proc.kill();
  process.exit(0);
}

run().catch(err => {
  console.error('Fatal error:', err);
  proc.kill();
  process.exit(1);
});
