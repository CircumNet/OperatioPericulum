#!/usr/bin/env node
const path = require('path'); const fs = require('fs');
const name = process.argv[2];
if (!name) { console.error('usage: plugin <name> [--file <path>]'); process.exit(2); }
const file = path.join(__dirname, 'plugins', name + '.js');
if (!fs.existsSync(file)) { console.error('plugin not found: ' + name); process.exit(1); }
const plugin = require(file);
let inputData = null; const hasFile = process.argv.includes('--file');
const args = process.argv.slice(3).filter(a => a !== '--file');
if (hasFile) { inputData = fs.readFileSync(args[0], 'utf-8'); args.shift(); }
Promise.resolve(plugin.run(args, inputData))
  .then(out => { if (out !== undefined) console.log(typeof out === 'string' ? out : JSON.stringify(out, null, 2)); })
  .catch(err => { console.error(err.message || err); process.exit(1); });
