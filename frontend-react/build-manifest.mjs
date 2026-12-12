import {createHash} from 'node:crypto';
import {readdirSync,readFileSync,writeFileSync} from 'node:fs';
import {resolve,relative,join} from 'node:path';
const root=resolve(import.meta.dirname);
const walk=dir=>readdirSync(dir,{withFileTypes:true}).flatMap(e=>e.isDirectory()?walk(join(dir,e.name)):[join(dir,e.name)]);
const paths=[...walk(join(root,'src')),join(root,'index.html'),join(root,'package.json'),join(root,'package-lock.json'),join(root,'vite.config.js')];
const files=Object.fromEntries(paths.sort().map(p=>[relative(root,p).replaceAll('\\','/'),createHash('sha256').update(readFileSync(p)).digest('hex')]));
writeFileSync(join(root,'dist','source-manifest.json'),JSON.stringify({version:1,files},null,2));
