/* Browser-mock regression suite: execute the original landing.js, not a rewrite. */
const fs = require("node:fs");
const path = require("node:path");
const js = fs.readFileSync(path.resolve(__dirname,"..","landing.js"),"utf8");
function setup({clipboard="ok",fallback=true,popup="ok",navfail=false}={}) {
    let copied="", opens=0, prevented=false;
    const doc={activeElement:null,body:{style:{}},handlers:{},addEventListener(k,f){this.handlers[k]=f},execCommand(){if(fallback==="throw")throw Error("denied");return fallback}};
    function elem(){return {hidden:false,disabled:false,value:"",textContent:"",handlers:{},addEventListener(k,f){this.handlers[k]=f},focus(){doc.activeElement=this},select(){this.selected=true},getClientRects(){return [1]},getAttribute(){return this.file}}}
    const ids=Object.fromEntries(["prompt-modal","generated-prompt","copy-status","modal-close","copy-and-open"].map(x=>[x,elem()]));
    ids["prompt-modal"].hidden=true;
    const ctas=Array.from({length:4},elem);
    const link=elem();link.file="BOOTSTRAP.md";
    const bad=elem();bad.file="https://bad.example";
    const focusables=[ids["modal-close"],ids["generated-prompt"],ids["copy-and-open"]];
    ids["prompt-modal"].querySelectorAll=()=>focusables;
    doc.getElementById=k=>ids[k];
    doc.querySelectorAll=q=>q==="[data-start-divertoscopio]"?ctas:[link,bad];
    const tab={closed:popup==="closed",opener:{},url:null,close(){this.closed=true},location:{replace(s){if(navfail)throw Error("blocked");tab.url=s}}};
    const win={open(){opens++;if(popup==="throw")throw Error("blocked");return popup==="blocked"?null:tab}};
    const nav={};
    if(clipboard!=="missing")nav.clipboard={writeText:async s=>{if(clipboard==="reject")throw Error("denied");copied=s}};
    new Function("document","navigator","window",js)(doc,nav,win);
    return {doc,ids,ctas,tab,link,bad,get opens(){return opens},get copied(){return copied},
        open(i=0){ctas[i].focus();ctas[i].handlers.click()},
        launch(){return ids["copy-and-open"].handlers.click()},
        key(key,shiftKey=false){prevented=false;doc.handlers.keydown({key,shiftKey,preventDefault(){prevented=true}});return prevented},
        status(){return ids["copy-status"].textContent}};
}
async function main(){
    const tests=[];
    async function run(name,f){try{tests.push({name,pass:!!(await f())})}catch(e){tests.push({name,pass:false,error:String(e)})}}
    const expected="https://github.com/massimilianobanini/divertoscopio\n\nIniziamo";
    for(let i=0;i<4;i++)await run("CTA "+(i+1)+" prompt canonico",()=>{let x=setup();x.open(i);return x.ids["generated-prompt"].value===expected&&!x.ids["prompt-modal"].hidden});
    await run("clipboard e navigazione",async()=>{let x=setup();x.open();await x.launch();return x.copied===expected&&x.tab.url==="https://chatgpt.com/"&&x.tab.opener===null&&!x.ids["copy-and-open"].disabled});
    await run("clipboard negata: fallback positivo",async()=>{let x=setup({clipboard:"reject"});x.open();await x.launch();return x.tab.url==="https://chatgpt.com/"});
    await run("clipboard assente: fallback positivo",async()=>{let x=setup({clipboard:"missing"});x.open();await x.launch();return x.tab.url==="https://chatgpt.com/"});
    await run("copia fallita: chiusura popup",async()=>{let x=setup({clipboard:"reject",fallback:false});x.open();await x.launch();return x.tab.closed&&x.tab.url===null&&x.status().includes("non è riuscita")});
    await run("fallback genera eccezione",async()=>{let x=setup({clipboard:"reject",fallback:"throw"});x.open();await x.launch();return x.tab.closed&&x.tab.url===null&&!x.ids["copy-and-open"].disabled});
    await run("popup bloccato: messaggio",async()=>{let x=setup({popup:"blocked"});x.open();await x.launch();return x.copied===expected&&x.status().includes("bloccato")});
    await run("popup lancia eccezione",async()=>{let x=setup({popup:"throw"});x.open();await x.launch();return x.status().includes("bloccato")});
    await run("popup chiuso",async()=>{let x=setup({popup:"closed"});x.open();await x.launch();return x.copied===expected&&x.tab.url===null&&x.status().includes("bloccato")});
    await run("navigazione fallita",async()=>{let x=setup({navfail:true});x.open();await x.launch();return x.tab.closed&&x.status().includes("non sono riuscito")});
    await run("doppio clic concorrente",async()=>{let x=setup();x.open();await Promise.all([x.launch(),x.launch()]);return x.opens===1});
    await run("Escape ripristina focus e scroll",()=>{let x=setup();x.open(2);return x.key("Escape")&&x.ids["prompt-modal"].hidden&&x.doc.activeElement===x.ctas[2]&&x.doc.body.style.overflow===""});
    await run("Tab avanti circolare",()=>{let x=setup();x.open();x.ids["copy-and-open"].focus();return x.key("Tab")&&x.doc.activeElement===x.ids["modal-close"]});
    await run("Tab indietro circolare",()=>{let x=setup();x.open();x.ids["modal-close"].focus();return x.key("Tab",true)&&x.doc.activeElement===x.ids["copy-and-open"]});
    await run("chiusura da overlay",()=>{let x=setup();x.open();x.ids["prompt-modal"].handlers.click({target:x.ids["prompt-modal"]});return x.ids["prompt-modal"].hidden});
    await run("click interno non chiude",()=>{let x=setup();x.open();x.ids["prompt-modal"].handlers.click({target:x.ids["generated-prompt"]});return !x.ids["prompt-modal"].hidden});
    await run("link GitHub e filtro esterno",()=>{let x=setup();return x.link.href==="https://github.com/massimilianobanini/divertoscopio/blob/main/BOOTSTRAP.md"&&!x.bad.href});
    const result={total:tests.length,pass:tests.filter(t=>t.pass).length,fail:tests.filter(t=>!t.pass)};
    console.log(JSON.stringify(result));
    if(result.fail.length)process.exitCode=1;
    return result;
}
main().catch(e=>{console.error(e);process.exitCode=1});
