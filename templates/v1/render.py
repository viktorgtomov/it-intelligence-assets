import json, sys, html, pathlib
from urllib.parse import urlparse
P=pathlib.Path(__file__).parent
HEADS=['Executive summary','Technology developments','Critical infrastructure & technology disruptions','Incidents & cybersecurity','What matters for enterprise I&T','EU & Netherlands relevance','Watch next','Editorial verification note']
ICONS=['newspaper','cpu','server-crash','shield-alert','briefcase-business','landmark','radar','clipboard-check']
COLORS={'neutral':'#5eead4','risk':'#f59e0b','impact':'#ef4444','resolved':'#22c55e','unknown':'#526174','revenue':'#80bcff'}
e=lambda x:html.escape(str(x),quote=True)
def icon(n):return f'<img width="30" height="30" alt="" style="display:block" src="https://raw.githubusercontent.com/viktorgtomov/it-intelligence-assets/main/icons/v1/{n}.png">'
def render(d):
 assert [s['heading'] for s in d['sections']]==HEADS
 sources={s['id']:s for s in d['sources']}; assert len(sources)==len(d['sources'])
 out=[]; plain=[d['date']]; used=set(); actions=[]
 for sec,ic in zip(d['sections'],ICONS):
  h=sec['heading']; plain.append(h); cards=[]
  for story in sec['stories']:
   title=story.get('title',''); status=story.get('status',''); meta=story.get('metadata',''); c=COLORS[story.get('tone','neutral')]; blocks=[]
   plain.extend([title,status,meta]);
   if title.startswith('Practical Actions for '):actions.append(title)
   for b in story['blocks']:
    k=b['type']; label=b.get('label',''); plain.append(label); prefix=f'<strong style="color:white">{e(label)}</strong><br>' if label else ''
    if k=='paragraph': x=b['text']; plain.append(x); blocks.append(f'<p style="margin:14px 0">{prefix}{e(x)}</p>')
    elif k=='list':
     plain.extend(f'{i}. {x}' for i,x in enumerate(b['items'],1)); blocks.append(prefix+'<ol>'+''.join(f'<li style="margin:8px 0">{e(x)}</li>' for x in b['items'])+'</ol>')
    elif k=='kpi':
     plain.extend([str(b['value']),b.get('caption','')]); blocks.append(f'<p>{prefix}<span style="font-size:28px;color:#5eead4;font-weight:bold">{e(b["value"])}</span><br>{e(b.get("caption",""))}</p>')
    elif k=='chart':
     rows=[]
     for r in b['rows']:
      v=float(r['percent']); assert 0<=v<=100; plain.append(f'{r["label"]}: {r["value"]}'); rows.append(f'<tr><td width="55">{e(r["label"])}</td><td><table role="presentation" width="100%" cellspacing="0"><tr><td bgcolor="#2db7a5" width="{v}%" height="18"></td><td bgcolor="#2a3b4e"></td></tr></table></td><td align="right" width="65">{e(r["value"])}</td></tr>')
     blocks.append(f'<div style="background:#101824;padding:14px;border-radius:8px">{prefix}<table role="presentation" width="100%" cellpadding="5">'+''.join(rows)+'</table>'+e(b.get('caption',''))+'</div>');plain.append(b.get('caption',''))
    elif k=='diagram':
     rows=[]; width=max(len(r) for r in b['rows'])
     for r in b['rows']:
      plain.append(' | '.join(n['text'] for n in r)); cells=''.join(f'<td colspan="{width if len(r)==1 else 1}" style="border:1px solid {COLORS[n.get("tone","unknown")]};padding:10px;text-align:center;background:#192332">{e(n["text"])}</td>' for n in r);rows.append('<tr>'+cells+'</tr>')
     arrow=f'<tr><td colspan="{width}" align="center">↓</td></tr>';blocks.append(prefix+'<table role="presentation" width="100%" cellspacing="5">'+arrow.join(rows)+'</table><p>'+e(b.get('caption',''))+'</p>');plain.append(b.get('caption',''))
    else: raise ValueError('Unsupported block '+k)
   links=[]
   for sid in story.get('source_ids',[]):
    s=sources[sid]; u=s['url']; assert urlparse(u).scheme in ('https','http') and urlparse(u).netloc; used.add(sid); plain.append(s['title']+': '+u);links.append(f'<a style="color:#80bcff;text-decoration:underline" href="{e(u)}">{e(s["title"])}</a>')
   cards.append(f'<table role="presentation" width="100%" style="background:#192332;border-radius:10px;border-left:3px solid {c};margin:18px 0 24px"><tr><td style="padding:18px">'+(f'<span style="border:1px solid {c};border-radius:16px;padding:3px 9px;color:{c};font-size:12px">{e(status)}</span>' if status else '')+(f'<h3 style="font-size:18px;color:white">{e(title)}</h3>' if title else '')+f'<p style="color:#a6b8cf;font-size:13px">{e(meta)}</p>'+''.join(blocks)+(f'<p style="border-top:1px solid #2a3b4e;padding-top:12px">Sources: {" · ".join(links)}</p>' if links else '')+'</td></tr></table>')
  out.append(f'<tr><td style="padding:18px;border-bottom:1px solid #2a3b4e"><table role="presentation"><tr><td width="42">{icon(ic)}</td><td style="font:bold 22px Arial;color:white">{e(h)}</td></tr></table>'+''.join(cards)+'</td></tr>')
 assert actions==['Practical Actions for Revenue Operations','Practical Actions for Cybersecurity']; assert used==set(sources)
 result=(P/'master.html').read_text().replace('{{DATE}}',e(d['date'])).replace('{{SECTIONS}}',''.join(out)); return result,'\n\n'.join(x for x in plain if x)
if __name__=='__main__':
 d=json.loads(pathlib.Path(sys.argv[1]).read_text()); h,t=render(d); pathlib.Path(sys.argv[2]+'.html').write_text(h);pathlib.Path(sys.argv[2]+'.txt').write_text(t)
