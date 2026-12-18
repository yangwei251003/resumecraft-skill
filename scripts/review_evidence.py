"""Build a private local review sheet. Use an empty private output path."""
import argparse
import json
from pathlib import Path


def candidates(profile):
    for i, job in enumerate(profile.get('internships_jobs', [])):
        value = job.get('quantified_impact')
        if isinstance(value, str) and value.strip():
            yield [value.strip(), f'internships_jobs[{i}].quantified_impact', value]
    for i, skill in enumerate(profile.get('skills', [])):
        proof = skill.get('evidence')
        if not isinstance(proof, str) or not proof.strip() or not skill.get('name'):
            continue
        label = ' · '.join(str(skill[k]) for k in ('name', 'level') if skill.get(k))
        yield [label, f'skills[{i}].evidence', proof]


def render(profile):
    rows = json.dumps(list(candidates(profile)), ensure_ascii=True).replace('<', r'\u003c')
    return """<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>body{font:17px/1.7 system-ui;color:#162e45;background:#f6f6ef;max-width:810px;margin:6vh auto;padding:18px;overflow-wrap:anywhere}
h1{line-height:1.25;font-size:clamp(28px,5vw,44px)}h2{font-size:21px}article,fieldset{background:white;border:1px solid #a2b3be;padding:clamp(16px,4vw,28px);margin:16px 0;min-width:0}
button,label{font:inherit;cursor:pointer;display:block;padding:10px;margin:6px 0}
button{border:none;background:#174d56;color:white}input{width:20px;height:20px;vertical-align:middle;accent-color:#145664}
output{display:block;background:#dcefe5;color:#104538;padding:16px;white-space:pre-line}
small{color:#46586d}button:focus-visible,input:focus-visible{outline:3px solid #8e4807;outline-offset:3px}</style><title>简历自评核对</title><small>本机草稿 / 文件可能包含个人资料，请勿公开</small>
<h1>哪些表述有依据？</h1><p>仅展示附有原始依据的技能与实习成果。请核实内容后逐条采纳，来源不随正文复制。</p>
<main></main><h2>采纳的表述</h2><output id="copy"></output>
<button id="download" disabled>下载已采纳文本</button>
<script>
const rows=""" + rows + """
const main=document.querySelector('main'),save=document.getElementById('download')
const chosen=new Set()
function update(){
 const lines=rows.filter((_,i)=>chosen.has(i)).map(r=>r[0])
 document.getElementById('copy').textContent=lines.join('\\n')||'尚未采纳任何表述'
 save.disabled=!lines.length
}
if(!rows.length)main.textContent='档案中没有可供核对的证据，请先补充。'
rows.forEach(([title,path,proof],i)=>{
 const item=document.createElement('article')
 for(const [tag,text] of [['h2',title],['small',path],['p',proof]]){
  const node=document.createElement(tag)
  node.textContent=text
  item.append(node)
 }
 const button=document.createElement('button')
 button.textContent='采纳'
 button.setAttribute('aria-pressed','false')
 button.onclick=()=>{
  if(chosen.has(i))chosen.delete(i)
  else chosen.add(i)
  button.textContent=chosen.has(i)?'撤回':'采纳'
  button.setAttribute('aria-pressed',String(chosen.has(i)))
  update()
 }
 item.append(button)
 main.append(item)
})
save.onclick=()=>{
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([document.getElementById('copy').textContent],{type:'text/plain;charset=utf-8'}))
 a.download='reviewed.txt'
 a.click()
 setTimeout(()=>URL.revokeObjectURL(a.href),2000)
}
update()
</script></html>"""


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('profile', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    content = render(json.loads(args.profile.read_text(encoding='utf-8-sig')))
    with args.output.open('x', encoding='utf-8') as stream:
        stream.write(content)
