/* Copied from Verbum (public/core-v100.js) so the narration reads exactly the verse text the app shows. */
function r5parse(raw){
 let doc=new DOMParser().parseFromString(raw,'text/html');
 let root=doc.querySelector('.main')||doc.querySelector('main')||doc.body;
 let spans=Array.from(root.querySelectorAll('span.verse,span.versenum,span[id^="V"]')).filter(el=>/^\s*\d+[a-z]?(?:[-–]\d+[a-z]?)?\s*$/i.test(el.textContent.trim()));
 if(!spans.length)throw Error('No verse markers');
 let rows=[];
 for(let i=0;i<spans.length;i++){
  let el=spans[i],n=el.textContent.trim();let range=doc.createRange();range.setStartAfter(el);
  if(i+1<spans.length)range.setEndBefore(spans[i+1]);else{let last=el.closest('div.p,div.q,div.q1,div.q2,div.m,div.pi,div.pi1,div.nb,div.li,div.li1,div.d')||el.parentElement;if(last&&last!==el){let tail=last;while(tail.nextElementSibling&&/^(q\d*|m|p|pi\d*|li\d*|nb|b)$/.test(tail.nextElementSibling.className))tail=tail.nextElementSibling;range.setEndAfter(tail)}else range.setEndAfter(el.parentElement)}
  let frag=range.cloneContents();
  frag.querySelectorAll('script,style,nav,header,footer,.footnote,.footnotes,.xref,.crossref,.fn,.x,.s,.s1,.s2,.s3,.ms,.ms1,.r,.sr,.chapter,.chapterlabel,.nav,.copyright,a.notemark,.popup,a[href^="#FN"],a[href^="#fn"],a[href^="#X"],a[href^="#x"],sup').forEach(x=>x.remove());
  let t=frag.textContent.replace(/\s+/g,' ').trim();if(t)rows.push([n,t]);
 }
 if(rows.length===0)throw Error('Incomplete chapter');  // verses the WEB omits (e.g. Acts 8:37) have no text and are skipped
 return rows;
}
module.exports = r5parse;
