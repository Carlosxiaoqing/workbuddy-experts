DEMO={'cards':[{'question':'夜间开放从几点开始？','quote':'每周三夜读从晚上七点开始。','source':'模拟调研摘录','location':'第 2 段'},{'question':'为什么不能把两笔借阅数相加？','quote':'北馆自动机的借阅数已计入两馆合计。','source':'模拟调研摘录','location':'第 5 段'}]}

def run(o):
    cards=[];seen=set()
    for c in items(o,'cards',200):
        q=txt(c['question'],260)
        check(q not in seen,'有重复题目，请核实。');seen.add(q)
        cards.append([q,txt(c['quote'],1200),txt(c['source']),txt(c['location'])])
    body="""<p id="count"></p><article><h2 id="q"></h2>
<div id="rear" hidden><blockquote id="quote"></blockquote><small id="source"></small></div></article>
<button id="show">查看原文</button><button id="yes" hidden>记住了</button><button id="again" hidden>再练一次</button>
<button id="redo" hidden>只练没记住的卡片</button><button id="reset" hidden>全部重来</button><p>仅供自练，刷新清空。引文和答案存放在本地网页中。</p>"""
    script='const deck='+json.dumps(cards,ensure_ascii=True).replace('<','\\u003c')+';'+"""
const el=id=>document.getElementById(id);let queue=deck,i=0,miss=[];
function paint(){
const end=i===queue.length;
el('count').textContent=end?'这一轮已完成，需重练 '+miss.length+' 张':(i+1)+' / '+queue.length;
el('q').textContent=end?(miss.length?'再练一轮？':'全部记住了'):queue[i][0];
el('rear').hidden=el('yes').hidden=el('again').hidden=true;
el('show').hidden=end;el('reset').hidden=!end;el('redo').hidden=!end||!miss.length;
}
el('show').onclick=()=>{el('rear').hidden=el('yes').hidden=el('again').hidden=false;el('show').hidden=true;el('quote').textContent=queue[i][1];el('source').textContent=queue[i][2]+' · '+queue[i][3]};
el('yes').onclick=()=>{i++;paint()};
el('again').onclick=()=>{miss.push(queue[i++]);paint()};
el('redo').onclick=()=>{queue=miss;i=0;miss=[];paint()};
el('reset').onclick=()=>{queue=deck;i=0;miss=[];paint()};paint()
"""
    return {'复习卡片.html':html('文献摘录复习卡片',body,script)}
