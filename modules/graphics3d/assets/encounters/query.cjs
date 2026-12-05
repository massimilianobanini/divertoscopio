/* Explicit, opt-in lookup. Prints only the requested environment or recipe. */
'use strict';
const C=require('./catalog.js');
try {
 const [environment,recipe,...extra]=process.argv.slice(2);
 if(extra.length)throw Error('Uso: node query.cjs [ambiente [ricetta]]');
 console.log(JSON.stringify(environment===undefined?C.environments():recipe===undefined?C.list(environment):C.resolve(environment,recipe),null,2));
} catch(e){console.error(e.message);process.exitCode=2;}
