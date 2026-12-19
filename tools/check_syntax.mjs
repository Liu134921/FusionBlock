// 用 AdGuard 官方解析器（@adguard/agtree）核一遍产物：任何一行解析不出来就报错。
import fs from 'node:fs';
import { RuleParser, AdblockSyntax } from '@adguard/agtree';

const files = process.argv.slice(2);
let bad = 0;
for (const f of files) {
  const lines = fs.readFileSync(f, 'utf8').split('\n');
  let n = 0;
  for (const raw of lines) {
    const l = raw.trim();
    if (!l || l.startsWith('!') || (l.startsWith('[') && l.endsWith(']'))) continue;
    n++;
    let ok = false;
    let why = '';
    try {
      const ast = RuleParser.parse(l, { syntax: AdblockSyntax.AdGuard });
      const type = ast?.category?.type ?? ast?.type;
      ok = Boolean(type) && type !== 'InvalidRule';
      why = type || 'InvalidRule';
    } catch (e) {
      why = e.message.split('\n')[0];
    }
    if (!ok) {
      bad++;
      if (bad <= 20) console.error(`${f}: ${why}\n  ${l.slice(0, 160)}`);
    }
  }
  console.log(`${f}: ${n} 条`);
}
if (bad) {
  console.error(`语法不合规 ${bad} 条`);
  process.exit(1);
}
