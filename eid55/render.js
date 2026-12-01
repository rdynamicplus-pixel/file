const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
for (const [f,w,h,o] of [['post.html',1080,1350,'eid55-post.png'],['story.html',1080,1920,'eid55-story.png']]){
 if(!require('fs').existsSync(f))continue;
 const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:Number(process.env.DSF||1)});
 await p.goto('file://'+process.cwd()+'/'+f);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(800);
 await p.screenshot({path:o});console.log(o);}
await b.close();})();
