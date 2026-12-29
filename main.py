import asyncio, json, os, re, time, unicodedata, urllib.request
from pathlib import Path
import secrets

URL='https://playerok.com/telegram/nft'
path=Path(os.getenv('DATA_DIR','/app/data'))/'playerok.json'
path.parent.mkdir(exist_ok=True,parents=True)
pair_code=secrets.token_urlsafe(16)
s=json.loads(path.read_text()) if path.exists() else dict(filters={},offset=0)
from statistics import median
from urllib.parse import quote
from urllib.error import HTTPError
from functools import lru_cache

COLLECTIONS = {'Myth Mask': 'myth-mask', 'Vice Cream': 'vice-cream', 'Timeless Book': 'timeless-book', 'Chill Flame': 'chill-flame', 'Mood Pack': 'mood-pack', 'Mighty Arm': 'mighty-arm', 'Pool Float': 'pool-float', 'Rare Bird': 'rare-bird', 'Victory Medal': 'victory-medal', 'New Year': 'new-year', 'Trojan Horse': 'trojan-horse', 'Durov’s Sunglasses': 'durovs-sunglasses', 'Resistance Dog': 'resistance-dog', 'Sandcastle': 'sandcastle', 'Surge Board': 'surfboard', 'Pink Flamingo': 'pink-flamingo', 'Snoop Dogg': 'snoop-dogg', 'Low Rider': 'low-rider', 'Plush Pepe': 'toad', 'Durov’s Cap': 'cap', 'Signet Ring': 'ring', 'Scared Cat': 'cat', 'Swiss Watch': 'watch', 'Vintage Cigar': 'cigarette', 'Spy Agaric': 'mushroom', 'Precious Peach': 'precious-peaches', 'Perfume Bottle': 'perfume', 'Ion Gem': 'ion-gems', 'Kissed Frog': 'frog', 'Sharp Tongue': 'lips', 'Astral Shard': 'astral-shards', 'Eternal Rose': 'rose', 'Lol Pop': 'lollipop', 'Evil Eye': 'eyes', 'Toy Bear': 'bear', 'Trapped Heart': 'heart', 'Loot Bag': 'loot-bags', 'Jelly Bunny': 'jelly', 'Love Potion': 'poison', 'Genie Lamp': 'lamp', 'Mini Oscar': 'oscar', 'Homemade Cake': 'cake', 'Skull Flower': 'flower', 'Berry Box': 'strawberry', 'Witch Hat': 'hood', 'Top Hat': 'hat', 'Hex Pot': 'cauldrons', 'Voodoo Doll': 'voodoo', 'Desk Calendar': 'calendar', 'Cookie': 'cookie', 'Spiced Wine': 'goblet', 'Party Sparkler': 'sparklers', 'Hanging Star': 'star', 'Bunny Muffin': 'muffins', 'Pet Snake': 'snake', 'Star Notepad': 'star-notepad', 'Flying Broom': 'broomstick', 'Eternal Candle': 'eternal-candles', 'Mad Pumpkin': 'pumpkin', 'Snow Mittens': 'snow-mittens', 'Jingle Bells': 'jingle-bells', 'Crystal Ball': 'ball', 'Record Player': 'record-players', 'Heroic Helmet': 'helmet', 'Ionic Dryer': 'fan', 'Jack-in-the-Box': 'jack-in-the-box', 'Tama Gadget': 'tama', 'Easter Egg': 'eggs', 'B-Day Candle': 'candles', 'Diamond Ring': 'diamond-ring', 'Bonded Ring': 'bonded-rings', 'Hypno Lollipop': 'hypno-lollipop', 'Cookie Heart': 'cookie-heart', 'Cupid Charm': 'cupid-charm', 'Sakura Flower': 'sakura-flower', 'Sleigh Bell': 'sleigh-bells', 'Neko Helmet': 'neko-helmet', 'Love Candle': 'love-candle', 'Magic Potion': 'magic-potion', 'Electric Skull': 'electric-skull', 'Ginger Cookie': 'ginger-cookie', 'Light Sword': 'light-sword', 'Winter Wreath': 'winter-wreaths', 'Santa Hat': 'santa-hat', 'Snow Globe': 'snow-globe', 'Jester Hat': 'jester-hat', 'Nail Bracelet': 'nail-bracelet', 'Candy Cane': 'candy-cane', 'Lunar Snake': 'lunar-snake', 'Big Year': 'big-year', 'Bow Tie': 'bow-tie', 'Restless Jar': 'restless-jar', 'Xmas Stocking': 'xmas-stocking', 'Snake Box': 'snake-box', 'Holiday Drink': 'holiday-drink', 'Lush Bouquet': 'lush-bouquet', 'Westside Sign': 'westside-sign', 'Snoop Cigar': 'snoop-cigar', 'Swag Bag': 'swag-bag', 'Gem Signet': 'gem-signet', 'Valentine Box': 'valentine-box', 'Whip Cupcake': 'whip-cupcake', 'Joyful Bundle': 'joyful-bundle', 'Jolly Chimp': 'jolly-chimp', 'Moon Pendant': 'moon-pendant', 'Stellar Rocket': 'stellar-rocket', 'Coconut': 'сoconut', 'Liberty Figure': 'statue-of-liberty', 'Torch of Freedom': 'torch-of-freedom', 'Briefcase': 'briefcase', 'Pen': 'pen', 'Artisan Brick': 'artisan-brick', 'Input Key': 'input-key', 'Sky Stilettos': 'sky-stilettos', 'Clover Pin': 'clover-pin', 'Fresh Socks': 'fresh-socks', 'Instant Ramen': 'instant-ramen', "Durov's Figurine": 'durovs-figurine', "Durov's Coat": 'durovs-coat', "Durov's Boots": 'durovs-boots', 'Ice Cream': 'ice-cream', 'Happy Brownie': 'happy-brownie', 'Mousse Cake': 'mousse-cake', 'Faith Amulet': 'faith-amulet', 'Spring Basket': 'spring-basket', 'Pretty Posy': 'pretty-posy', 'Bling Binky': 'bling-binky', 'Money Pot': 'money-pot ', 'Gravestone': 'gravestone', 'Coffin': 'coffin', 'Mask': 'mask', 'Money Bouquet': 'money-bouquet', 'Golden Pacifier': 'golden-pacifier', 'Gold Pot': 'gold-pot', 'UFC Strike': 'ufc-strike', "Khabib's Papakha": 'khabibs-papakha', 'Heart Locket': 'heart-locket', 'Mirage Lamp': 'mirage-lamp', 'Lucky Locket': 'lucky-locket', 'Другое': 'other'}
WATCH = {'backdrops': ['Amber', 'Aquamarine', 'Azure Blue', 'Battleship Grey', 'Black', 'Burgundy', 'Cappuccino', 'Caramel', 'Carrot Juice', 'Chestnut', 'Chocolate', 'Cobalt Blue', 'Copper', 'Coral Red', 'Cyberpunk', 'Dark Lilac', 'Desert Sand', 'Electric Indigo', 'Electric Purple', 'Emerald', 'English Violet', 'Fandango', 'French Blue', 'Grape', 'Hunter Green', 'Indigo Dye', 'Ivory White', 'Jade Green', 'Khaki Green', 'Lavender', 'Lemongrass', 'Light Olive', 'Malachite', 'Midnight Blue', 'Mint Green', 'Moonstone', 'Mystic Pearl', 'Navy Blue', 'Neon Blue', 'Onyx Black', 'Orange', 'Pacific Cyan', 'Pacific Green', 'Persimmon', 'Pine Green', 'Pistachio', 'Platinum', 'Pure Gold', 'Purple', 'Raspberry', 'Roman Silver', 'Rosewood', 'Sapphire', 'Satin Gold', 'Shamrock Green', 'Silver Blue', 'Sky Blue', 'Steel Grey', 'Strawberry', 'Turquoise'], 'models': ['Amazon', 'Asteroid', 'Ball Pit', 'Blue Bezel', 'Blue Daytona', 'Bronze Age', 'Bruce Wayne', 'Cherry Time', 'Chromatic', 'Copper Clock', 'Cupid Clock', 'Day Trader', 'Day-Date', 'DeLorean', 'Diamond Ring', 'Dr. Strange', 'El Dorado', 'Full Tint', 'Future Watch', 'Galactic Year', 'Gameboy', 'Gold Band', 'Helicopter', 'Iced Out', 'Inception', 'Infinite Loop', 'Intergalactic', 'Memory Flash', 'Outer Space', 'Patrician', 'Patriot', 'Pink Cycle', 'Pip-Boy', 'Platinum', 'Pot of Gold', 'Rockefeller', 'Royal Purple', 'Salvador', 'Sean Connery', 'Secret Agent', 'Sovereign', 'Spacewalk', 'Sputnik', 'Tachymeter', 'The Grid', 'The Original', 'Timeless', 'Top Gun', 'Xenowatch', 'Zenith']}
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

# Keep the original account, subscriptions and pause state.
s.setdefault('attrs2',{})
s.setdefault('history2',{})
s.setdefault('market2',{})
s.setdefault('discount2',{})
s.setdefault('interval',20)
s.setdefault('clean',True)
s['mode']='main'
s.setdefault('seed',secrets.randbits(32))
lookup={norm(k):k for k in COLLECTIONS}
quick='⌚ Swiss Watch ≤ 6 000 ₽'
new='➕ Коллекция'
current='🏷 Сейчас'
market='📊 Сравнение'
speed='⏱ Частота'
status='🔄 Статус'
clean_on='🛡 Фильтр включён'
clean_off='🛡 Фильтр выключен'
prev,next_='◀️ Назад','Далее ▶️'
anymodel,anybg='Любая модель','Любой фон'
prices=['1000','2500','5000','6000','8000','10000','Без лимита']
wanted=set()
due={}
def group(k):
    return lookup.get(norm(k.split(',')[0]),'')
def terms(k):
    return [norm(i) for i in k.split(',')[int(bool(group(k))):] if norm(i)]
def ask(text,items=(),n=2):
    return text,[items[i:i+n] for i in range(0,len(items),n)]+[[home]]

@lru_cache(maxsize=32)
def attributes(c):
    if c=='Swiss Watch':
        return WATCH
    fallback={'Myth Mask':['Tragic Muse'],'Durov’s Cap':[]}
    slug=re.sub('[^a-z0-9]+','_',c.lower().replace('’','').replace("'","")).strip('_')
    url='https://raw.githubusercontent.com/ssamy2/TelegramGiftsAssests/main/models/'+slug+'/prices.json'
    try:
        with urllib.request.urlopen(url,timeout=5) as r:
            d=json.load(r)
        choices={k:sorted(x for x in d.get(k,{}) if 0<len(x)<=42 and ',' not in x and norm(x))
                 for k in ['models','backdrops']}
    except Exception:
        choices={}
    return {'models':choices.get('models') or fallback.get(c,[]),
            'backdrops':choices.get('backdrops') or WATCH['backdrops']}

def choose(mode,page=0):
    s.update(mode=mode,page=page)
    if mode=='collection':
        items=['Swiss Watch']+sorted(set(COLLECTIONS)-{'Swiss Watch'})
        label='Выбери коллекцию или напиши название.'
        top=[]
    else:
        c=s['draft'][0]
        items=attributes(c)[mode]
        top=[anymodel if mode=='models' else anybg]
        label=c+' • '+('модель' if mode=='models' else 'фон')+'. Ищу слова в заголовке. Можно написать вручную.'
    start=page*10
    nav=([prev] if page else [])+([next_] if len(items)>start+10 else [])
    return ask(label,top+items[start:start+10]+nav)

def summary(note=''):
    s['mode']='main'
    lines=['⌚ Playerok NFT 2.0'+(' • пауза' if s.get('paused') else ''),note,
           f"Интервал от {s['interval']} с • фильтр "+('вкл' if s['clean'] else 'выкл')]
    for k,v in s['filters'].items():
        pct=s['discount2'].get(k,0)
        lines.append(k+' • '+(f'≤ {v} ₽' if v else 'любой бюджет')+(f' • ниже медианы на {pct}%+' if pct else ''))
    lines.append(s.get('status','Жду проверку…' if s['filters'] else 'Добавь подписку для проверки.'))
    return '\n'.join(filter(None,lines)),[[quick],[new,edit],[current,market],[speed,clean_on if s['clean'] else clean_off],[delete,resume if s.get('paused') else pause],[status]]

def subscribe(k,v,pct):
    if len(s['filters'])>=15 and k not in s['filters']:
        return summary('Максимум 15 подписок.')
    changed=(s['filters'].get(k)!=v or s['discount2'].get(k,0)!=pct)
    s['filters'][k]=v
    s['discount2'][k]=pct
    if changed:
        s['history2'].pop(k,None)
        s['market2'].pop(k,None)
    due[group(k)]=0
    note='Сохранено. При первой проверке покажу лучшее совпадение, затем новые лоты и снижение цены.'
    if not group(k):
        note+=' Название вне каталога — ищу в общей ленте.'
    return summary(note)

def menu(t):
    f=s['filters']
    m=s['mode']
    if t in [home,status,'/menu','/start','/status']:
        return summary()
    if t==quick and 'Swiss Watch' in f:
        s['mode']='quick_confirm'
        return ask('Заменить текущий лимит Swiss Watch на 6 000 ₽ без условия по медиане?', ['Да, 6 000 ₽'])
    if t==quick or (m=='quick_confirm' and t=='Да, 6 000 ₽'):
        return subscribe('Swiss Watch',6000,0)
    if t in [new,add]:
        return choose('collection')
    if t in [pause,resume]:
        s['paused']=t==pause
        return summary()
    if t==speed:
        s['mode']='speed'
        return ask('Интервал в секундах. Несколько коллекций проверяются по очереди.',['15','20','30','60'])
    if t in [clean_on,clean_off]:
        s['clean']=t==clean_off
        return summary('Фильтр по словам в заголовке. Перед покупкой проверь условия продавца.')
    if t in [edit,delete,current,market]:
        if not f:
            return summary('Сначала добавь коллекцию.')
        s['mode']=t
        return ask('Выбери подписку',list(f),1)
    if m=='speed' and t in ('15','20','30','60'):
        s['interval']=int(t)
        due.clear()
        return summary()
    if m in [edit,delete,current,market] and t in f:
        if m==delete:
            for d in [f,s['attrs2'],s['history2'],s['market2'],s['discount2']]:
                d.pop(t,None)
            wanted.discard(t)
            return summary('Подписка удалена.')
        if m==market:
            return summary(t+' • '+s['market2'].get(t,'Нет данных. Дождись проверки.'))
        if m==current:
            if s.get('paused'):
                return summary('Сначала сними паузу.')
            wanted.add(t)
            due[group(t)]=0
            return summary('После проверки покажу до трёх подходящих лотов.')
        s['fields']=s['attrs2'].get(t,{})
        s.update(mode='price',key=t)
        return ask('Максимум в ₽ или своя сумма',prices)
    if m in ('collection','models','backdrops'):
        if t in [prev,next_]:
            return choose(m,max(0,s['page']+(1 if t==next_ else -1)))
        if not norm(t) or len(t)>42 or ',' in t or t.startswith('/'):
            return ask('Введи одно название до 42 символов.')
        if m=='collection':
            c=lookup.get(norm(t),t)
            s['draft']=[c]
            s['fields']={}
            return choose('models')
        if t not in [anymodel,anybg]:
            s['draft'].append(t)
            s['fields'][m]=t
        if m=='models':
            return choose('backdrops')
        s.update(mode='price',key=', '.join(s['draft']))
        return ask(s['key']+' • максимум в ₽ или своя сумма',prices)
    if m=='price':
        v=re.sub(r'[\s₽]','',t)
        if t!='Без лимита' and not re.fullmatch('[1-9][0-9]{0,8}',v):
            return ask('Введи целую сумму в рублях.',prices)
        s.update(mode='pct',amount=0 if t=='Без лимита' else int(v))
        return ask('Дополнительно ниже медианы? Для процента нужно 5 других продавцов с такими же фильтрами.',['Только лимит','5%','10%','15%','20%','30%'])
    if m=='pct' and t in ['Только лимит','5%','10%','15%','20%','30%']:
        if len(f)<15 or s['key'] in f:
            s['attrs2'][s['key']]=s.get('fields',{})
        return subscribe(s['key'],s['amount'],0 if t=='Только лимит' else int(t[:-1]))
    return summary()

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
                        if s.get("mode")=="collection" and t not in [prev,next_,home] and norm(t) in lookup:
                            await asyncio.to_thread(attributes,lookup[norm(t)])
                        text,keys=menu(t)
                        await asyncio.to_thread(api,'sendMessage',chat_id=chat['id'],text=text,
                            reply_markup=dict(keyboard=keys,resize_keyboard=True))
                s['offset']=u['update_id']+1
                save()
        except Exception as e:
            print('Telegram',type(e).__name__,getattr(e,'code',''))
            await asyncio.sleep(5)

def fetch(c):
    filters={"gameIds":["1ed5d49c-9e13-69d0-3089-fe18e371a177"],
             "gameCategoryIds":["1efcc43d-d46b-6b10-9805-49c1107e28b3"]}
    page={"groups":8,"seed":s['seed']}
    if c:
        filters['attributes']=[dict(field='type',type='SELECTOR',values=[COLLECTIONS[c]])]
        page['order']='PRICE_ASC'
    req=urllib.request.Request('https://api.playerok.com/v1/catalog/items/category-feed',
        json.dumps(dict(filter=filters,page=page)).encode(),{'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=20) as r:
        data=json.load(r)
    items=data['items']
    if not items and data.get('totalCount')!=0:
        raise ValueError('empty feed')
    rows={}
    for x in items:
        price=x.get('price')
        if not (x.get('slug') and x.get('name') and isinstance(price,(int,float)) and price>0):
            continue
        path='/products/'+quote(x['slug'],safe='-._~')
        rows[path]=dict(path=path,price=price,title=x['name'],id=x.get('id') or path,
                        seller=(x.get('seller') or {}).get('id'),
                        photo=(x.get('attachment') or {}).get('url') or '')
    if items and not rows:
        raise ValueError('unexpected format')
    return sorted(rows.values(),key=lambda x:x['price'])

bait=re.compile(r'розыгр|разыгр|лотере|аренд|прокат|временно\b|на\s+час\b|рулет|рандом|случайн|шанс\b|кейс|билет|ставк[аиу]|предоплат|доплат|бронь|залог|цена\s*(?:от\b|условн|неверн|не\s*оконч)|\bот\s*\d+\s*(?:₽|руб)|цен[ау]\s*в\s*(?:лс|чат)|куплю|ищу\b|обменяю|копия|реплик|скриншот|только\s*фото|\b(?:rent|giveaway|raffle|random|lottery|fake|replica)\b',re.I)
def matches(k,x):
    title=unicodedata.normalize('NFKC',x['title']).replace('\u200b','')
    if s['clean'] and (bait.search(title) or re.search(r'(?:\b1\s*/\s*\d+|фрагмент подарка|часть подарка|цена за ссылку|лишь шанс|розыгрыш|предзаказ|без подарка|не сам подарок)',title,re.I)):
        return False
    if terms(k) and re.search(r'на выбор|любая модель|любой фон',title,re.I):
        return False
    name=norm(title)
    for a in terms(k):
        aliases={a}
        if a==norm(s['attrs2'].get(k,{}).get('backdrops','')):
            if a=='onyxblack':
                aliases.update(['blackbackground','blackbackdrop','черныйфон','чёрныйфон','фончерный','фончёрный'])
            if a=='midnightblue':
                aliases.add('полуночныйсиний')
        if not any(w in name for w in aliases):
            return False
    return True

def reference(rows,exclude=None):
    offers={}
    for x in rows:
        who=x['seller']
        if who and who!=exclude:
            offers[who]=min(offers.get(who,x['price']),x['price'])
    return (median(offers.values()) if len(offers)>=5 else None),len(offers)

def rub(v):
    return f'{v:,.0f} ₽'.replace(',',' ')

async def send(x,reason,keys,ref,n):
    link='https://playerok.com'+x['path']
    price=x['price']
    comp=f'Мало данных для сравнения ({n}/5 продавцов)'
    if ref:
        diff=(price/ref-1)*100
        comp=f'Медиана минимумов {n} других продавцов — {rub(ref)} ({diff:+.1f}%)'
    text=f"{reason} • {rub(price)}\n{', '.join(keys)[:150]}\n{x['title'][:210]}\n{comp}\n{link}"
    options=dict(chat_id=s['owner'],reply_markup={'inline_keyboard':[[dict(text='Открыть объявление ↗',url=link)]]})
    if x['photo'].startswith('https://i.playerok.com/') and len(text.encode('utf-16-le'))<=2048:
        try:
            await asyncio.to_thread(api,'sendPhoto',photo=x['photo'],caption=text,**options)
            return
        except HTTPError as e:
            if e.code!=400:
                raise
    await asyncio.to_thread(api,'sendMessage',text=text[:4000],**options)

async def scan(c,rows):
    now=time.strftime('%d.%m %H:%M МСК',time.gmtime(time.time()+10800))
    pending={}
    notes=[]
    updates={}
    for k,limit in list(s['filters'].items()):
        if group(k)!=c:
            continue
        pct=s['discount2'].get(k,0)
        old=s['history2'].get(k)
        history=dict(old or {})
        matched=[x for x in rows if matches(k,x)]
        ref,n=reference(matched)
        eligible=[]
        manual=k in wanted
        for x in matched:
            p=x['price']
            ident=x['id']
            before=history.pop(ident,None)
            history[ident]=p
            if limit and p>limit:
                continue
            other,count=reference(matched,x['seller'])
            if pct and (not other or p*100>other*(100-pct)):
                continue
            eligible.append(x)
            reason=None
            if manual and len(eligible)<=3:
                reason='🏷 Сейчас'
            elif old is None:
                if len(eligible)==1:
                    reason='⭐ Лучшее сейчас'
            elif before is None:
                reason='🔔 Впервые в выдаче'
            elif p<before:
                reason='📉 Было '+rub(before)
            if reason:
                entry=pending.setdefault(ident,[x,reason,[],other,count])
                entry[2].append(k)
        info=f'{now} • проверено {len(rows)}, совпало {len(matched)}, подходят {len(eligible)}'
        if matched:
            info+='\nМинимум '+rub(matched[0]['price'])
        info+=f' • продавцов {n}'+(' • медиана минимумов '+rub(ref) if ref else ' • для медианы нужно 5')
        if pct and not eligible:
            info+='\nДля скидки нужно 5 других продавцов и цена ниже порога.'
        s['market2'][k]=info
        if manual or (old is None and not eligible):
            notes.append(k+'\n'+info)
        wanted.discard(k)
        updates[k]=(limit,pct,dict(list(history.items())[-600:]))
    sent=s.setdefault('delivered2',[])
    for x,reason,keys,other,count in pending.values():
        if s.get('paused'):
            return
        keys=[k for k in keys if k in s['filters']]
        marker=[x['id'],x['price']]
        if not keys or (marker in sent and reason not in ['🏷 Сейчас','⭐ Лучшее сейчас']):
            continue
        await send(x,reason,keys,other,count)
        sent.append(marker)
        del sent[:-500]
        save()
        await asyncio.sleep(1.1)
    if notes:
        await asyncio.to_thread(api,'sendMessage',chat_id=s['owner'],text='\n\n'.join(notes)[:3900])
    for k,(limit,pct,history) in updates.items():
        if s['filters'].get(k)==limit and s['discount2'].get(k,0)==pct:
            s['history2'][k]=history
    s['status']=now+' • '+(c or 'Общая лента')+f' • {len(rows)} лотов'
    save()

async def monitor():
    failures=0
    while True:
        groups=list(dict.fromkeys(group(k) for k in s['filters']))
        if not groups or s.get('paused') or not s.get('owner'):
            await asyncio.sleep(2)
            continue
        c=min(groups,key=lambda g:due.get(g,0))
        if due.get(c,0)>time.monotonic():
            await asyncio.sleep(1)
            continue
        start=time.monotonic()
        due[c]=start+s['interval']
        try:
            rows=await asyncio.to_thread(fetch,c)
            if not s.get('paused'):
                await scan(c,rows)
            failures=0
            await asyncio.sleep(max(1,4-(time.monotonic()-start)))
        except Exception as e:
            failures+=1
            code=getattr(e,'code','')
            print('Monitor',type(e).__name__,code,flush=True)
            wait=min(600,30*2**min(failures,5))
            if code==429:
                retry=e.headers.get('Retry-After','') if e.headers else ''
                wait=max(wait,int(retry) if retry.isdigit() else 120)
            s['status']=f'⚠️ Ошибка {code} • повтор через {wait} с'
            if failures==3:
                try:
                    await asyncio.to_thread(api,'sendMessage',chat_id=s['owner'],text=s['status'])
                except Exception:
                    pass
            await asyncio.sleep(wait)

async def main():
    if not os.getenv('BOT_TOKEN'):
        raise SystemExit('Добавь BOT_TOKEN в Variables')
    if not s.get('owner'):
        print('Личная команда для привязки (не публикуйте): /start '+pair_code,flush=True)
    await asyncio.gather(poll(),monitor())

if __name__=='__main__':
    asyncio.run(main())
