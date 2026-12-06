from app import Team, external, PUBLIC
import json, sys
from pathlib import Path
if '--compare' in sys.argv:
    question='Сколько длится индивидуальная консультация и чем определяется количество?'
    results={}
    for name,ctx in [('full',PUBLIC),('short',next(x for x in PUBLIC.splitlines() if x.startswith('[P2]')))]:
        try: results[name]=external(question,ctx)
        except Exception as e: results[name]={'error':str(e),'usage':None,'seconds':None}
    Path('comparison.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8'); print(results); sys.exit()
base='Сколько консультаций мне включено по договору? Если есть, составь запрос.'
cases=[('positive','positive',[base,'да','подтверждаю']),('negative','negative',[base,'да']),('missing','missing',[base,'да']),('refusal','positive',[base,'нет']),('offline','offline',[base,'да']),('normal',None,[base,'да']),('clarification','positive',[base,'тема: настройка Qwen','да','А по дополнению?','Тогда составь запрос']),('mixed','positive',['Сколько длится консультация и сколько мне положено?','да']),('changed','positive',[base,'да','новые условия','нет'])]
out=[]
for name,mode,questions in cases:
    t=Team(mode,True); out.append('\n## '+name)
    for q in questions:
        start=len(t.trace); answer=t.turn(q); out.extend(['Клиент: '+q,'Система: '+answer,'Трасса: '+json.dumps(t.trace[start:],ensure_ascii=False)])
    if name in ('negative','missing','refusal','offline','normal','changed'): assert t.draft is None
    if name in ('positive','clarification'): assert t.draft and t.result['count']==4
    if name=='refusal': assert not any(x['role']=='Специалист по договору' for x in t.trace)
Path('dialogs.md').write_text('\n\n'.join(out),encoding='utf-8'); print('9 сценариев выполнены; ключевые утверждения проверены')
