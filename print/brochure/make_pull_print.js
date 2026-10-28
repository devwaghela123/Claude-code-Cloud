// Builds out/avitor_pull_card_PRINT.pdf: one page per ?p= view of avitor_pull_print.html, at real size.
// Run: node make_pull_print.js   (then merge: python merge step below writes the single PDF)
const {chromium}=require('playwright');const path=require('path');
const PAGES=[['sleeve',282,273],['sleeve_die',282,273],['sleeve_foil',282,273],['card_front',142,269.5],['card_back',142,269.5],['card_die',142,269.5],['spec',210,297]];
(async()=>{const b=await chromium.launch();const p=await b.newPage();
 for(const [k,w,h] of PAGES){
  await p.goto('file://'+path.resolve(__dirname,'avitor_pull_print.html')+'?p='+k);
  await p.waitForFunction(()=>document.title=='ready');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
  await p.pdf({path:path.resolve(__dirname,'out','_'+k+'.pdf'),width:w+'mm',height:h+'mm',printBackground:true,pageRanges:'1'});}
 await b.close();})();
