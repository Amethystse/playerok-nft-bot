import asyncio, json, os, re, time, unicodedata, urllib.request
from pathlib import Path
import secrets

URL='https://playerok.com/telegram/nft'
path=Path(os.getenv('DATA_DIR','/app/data'))/'playerok.json'
path.parent.mkdir(exist_ok=True,parents=True)
pair_code=secrets.token_urlsafe(16)
s=json.loads(path.read_text()) if path.exists() else dict(filters={},offset=0)
models=['Myth Mask, Tragic Muse','Liberty Figure, Carrara','Liberty Figure, Red Porcelaine','Snoop Dogg, Cold Topaz','Myth Mask','Liberty Figure','Ice Cream','Plush Pepe','Durov’s Cap','Heart Locket','Easter Egg','Chill Flame']
prices=['500','1000','1500','2000','2500','5000','10000','Без лимита']
home='🏠 Меню'
add='➕ Модель'
edit='💰 Изменить цену'
delete='🗑 Удалить'
pause='⏸ Пауза'
resume='▶️ Продолжить'

def save():
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(s,ensure_ascii=False))
    tmp.replace(path)

def norm(t):
    return ''.join(c for c in unicodedata.normalize('NFKC',t).casefold() if c.isalnum())

def api(method,**data):
    req=urllib.request.Request('https://api.telegram.org/bot'+os.environ['BOT_TOKEN']+'/'+method,
        json.dumps(data).encode(),{'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=40) as r:
        return json.load(r)['result']

def menu(t):
    f=s['filters']
    main=[[add,edit],[delete,resume if s.get('paused') else pause],['🔄 Статус']]
    mode=s.get('mode')
    def ask(msg,items,n=2):
        return msg,[items[i:i+n] for i in range(0,len(items),n)]+[[home]]
    if t in [home,'/start','/menu','🔄 Статус']:
        pass
    elif t==add:
        s['mode']='model'
        options=list(dict.fromkeys(list(f)+models))
        return ask('Выбери подарок или введи название. Для точной модели укажи обе фразы через запятую, например Myth Mask, Tragic Muse.',options,1)
    elif t in [edit,delete] and f:
        s['mode']=t
        return ask('Выбери подписку',list(f),1)
    elif t in [pause,resume]:
        s['paused']=t==pause
    elif mode==delete and t in f:
        del f[t]
    elif mode=='model' or (mode==edit and t in f):
        if len(t)>60 or not all(norm(x) for x in t.split(',')) or t.startswith('/'):
            return ask('Введи название до 60 символов.',[])
        if len(f)>=15 and t not in f:
            return ask('Уже есть 15 подписок. Удали одну.',[])
        s.update(mode='price',model=t)
        return ask(t+' • максимум в ₽? Можно написать свою сумму.',prices)
    elif mode=='price':
        if t!='Без лимита' and not re.fullmatch('[1-9][0-9]{0,8}',t):
            return ask('Выбери лимит или введи целое число рублей.',prices)
        f[s['model']]=0 if t=='Без лимита' else int(t)
    s['mode']='main'
    lines=[('⏸ Пауза' if s.get('paused') else '🔎 Playerok NFT'),s.get('status','Ожидаю первую проверку')]
    lines.extend(k+' • '+(f'до {v} ₽' if v else 'без лимита') for k,v in f.items())
    if not f:
        lines.append('Нажми «➕ Модель», чтобы начать.')
    return '\n'.join(lines),main

async def poll():
    while True:
        try:
            updates=await asyncio.to_thread(api,'getUpdates',offset=s['offset'],timeout=25,allowed_updates=['message'])
            for u in updates:
                m=u.get('message',{})
                chat=m.get('chat',{})
                t=m.get('text','').strip()
                if chat.get('type')=='private' and t:
                    if not s.get('owner') and t=='/start '+pair_code:
                        s['owner']=chat['id']
                        save()
                        t='/start'
                    if chat['id']==s.get('owner'):
                        text,keys=menu(t)
                        await asyncio.to_thread(api,'sendMessage',chat_id=chat['id'],text=text,
                            reply_markup=dict(keyboard=keys,resize_keyboard=True))
                s['offset']=u['update_id']+1
                save()
        except Exception as e:
            print('Telegram',type(e).__name__,getattr(e,'code',''))
            await asyncio.sleep(5)

def fetch():
    payload={"filter":{"gameIds":["1ed5d49c-9e13-69d0-3089-fe18e371a177"],
                       "gameCategoryIds":["1efcc43d-d46b-6b10-9805-49c1107e28b3"]},
             "page":{"groups":8,"seed":s.setdefault("seed",secrets.randbits(32))}}
    req=urllib.request.Request("https://api.playerok.com/v1/catalog/items/category-feed",
        json.dumps(payload).encode(),{"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=25) as r:
        items=json.load(r)["items"]
    return [("/products/"+x["slug"],x["name"],x["price"]) for x in items
            if x.get("slug") and x.get("name") and isinstance(x.get("price"),(int,float))]

async def scan(rows):
    if not rows:
        raise ValueError('empty')
    first='seen' not in s
    seen=dict.fromkeys(s.get('seen',[]))
    for link,title,rub in rows:
        if link in seen:
            continue
        if not first and not s.get('paused'):
            hits=[k for k,v in s['filters'].items() if (not v or rub<=v) and
                  all(norm(word) in norm(title) for word in k.split(','))]
            if hits:
                await asyncio.to_thread(api,'sendMessage',chat_id=s['owner'],
                    text=f'🔔 {rub} ₽ • {hits[0]}\n{title[:600]}',
                    reply_markup={'inline_keyboard':[[dict(text='Открыть на Playerok',url='https://playerok.com'+link)]]})
                s['seen']=(list(seen)+[link])[-20000:]
                save()
                await asyncio.sleep(1.1)
        seen[link]=None
    s['seen']=list(seen)[-20000:]
    s['status']=time.strftime('%d.%m %H:%M UTC',time.gmtime())+f' • карточек {len(rows)}'
    save()

async def monitor():
    failures=0
    while True:
        if s['filters'] and not s.get('paused'):
            try:
                await scan(await asyncio.to_thread(fetch))
                failures=0
            except Exception as e:
                failures+=1
                print('Scan',type(e).__name__,getattr(e,'code',''),flush=True)
                s['status']='⚠️ Ошибка проверки или отправки. Повторю автоматически.'
                if failures==3:
                    try:
                        await asyncio.to_thread(api,'sendMessage',chat_id=s['owner'],text=s['status'])
                    except Exception:
                        pass
        await asyncio.sleep(min(60*2**min(failures,3),480) if s['filters'] else 3)

async def main():
    if not os.getenv('BOT_TOKEN'):
        raise SystemExit('Заполните поле Bot Token в Bothost')
    if not s.get('owner'):
        print('Личная команда для привязки в чате с ботом (не публикуйте): /start '+pair_code,flush=True)
    await asyncio.gather(poll(),monitor())

if __name__=='__main__':
    asyncio.run(main())
