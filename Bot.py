import os, json, urllib.request, uuid, threading, time
BOT_TOKEN=os.environ["BOT_TOKEN"]; TV_KEY=os.environ["TOOLVERIO_KEY"]; RN_KEY=os.environ.get("RENQIS_KEY",""); SMF_KEY=os.environ.get("SMF_KEY",""); ADMIN_ID=int(os.environ.get("ADMIN_ID","0"))
SELL={"p30":5.38,"p29":1.70,"p68":0.99,"p71":1.44,"p72":0.90,"p73":2.81,"p65":1.98,"p76":6.19,"p18":1.94,"p63":7.15,"p33":1.62,"p39":3.11,"p35":1.06,"p51":0.47,"p75":2.38,"p27":0.97,"p25":8.99,"p55":0.53,"p21":0.06}
def tg(method,data):
    req=urllib.request.Request(f"https://api.telegram.org/bot{BOT_TOKEN}/{method}",data=json.dumps(data).encode(),headers={"Content-Type":"application/json"})
    try: return json.load(urllib.request.urlopen(req,timeout=30))
    except Exception: return {}
def tv(path,method="GET",body=None,idem=None):
    h={"Authorization":f"Bearer {TV_KEY}","Content-Type":"application/json"}
    if idem: h["Idempotency-Key"]=idem
    req=urllib.request.Request("https://api.toolverio.com"+path,data=json.dumps(body).encode() if body else None,headers=h,method=method)
    return json.load(urllib.request.urlopen(req,timeout=30))
def products():
    return [p for p in tv("/v1/products")["products"] if p["id"] in SELL and p.get("in_stock")]
def rn_products():
    if not RN_KEY: return []
    req=urllib.request.Request("https://api.renqis.online/api/reseller/v1/products",headers={"X-API-Key":RN_KEY,"User-Agent":"Mozilla/5.0"})
    return [x for x in json.load(urllib.request.urlopen(req,timeout=30)).get("products",[]) if x.get("inStock")]
SMF={21:("ChatGPT Plus 1M UPI No Warranty",2.57,"chatgpt"),52:("ChatGPT Go 1M 25D Warranty",1.80,"chatgpt"),102:("Gemini Plus Student 12M",1.98,"gemini"),99:("Gemini Pro 3M No Card",3.69,"gemini"),73:("Gemini Plus 6M No Card",3.85,"gemini"),75:("CapCut Pro 7D Full Warranty",0.50,"capcut"),1:("CapCut Pro 1M 25D Warranty",1.93,"capcut"),74:("CapCut Pro 1M Full Warranty",1.93,"capcut"),95:("Canva Pro Slot 3 Years No Warranty",0.29,"design"),10:("Canva Pro Slot 3 Years 1Y Warranty",1.06,"design"),98:("Surfshark VPN 2 Months 1 Device",1.49,"vpn"),101:("Surfshark VPN 1M Full Warranty",1.49,"vpn"),37:("Surfshark VPN 2M Unlimited Device",3.49,"vpn"),14:("NordVPN 1M 25D Warranty",2.69,"vpn"),61:("HMA VPN Key 20-30D",1.55,"vpn"),92:("ExpressVPN 1 Month",1.99,"vpn"),96:("Proton VPN 1M 25D Warranty",2.38,"vpn"),46:("LinkedIn Career Premium 3M",1.49,"design"),47:("Amazon Prime 1M",0.99,"design"),58:("Crunchyroll Premium 1M",0.79,"design"),63:("Spotify Premium 3M Redeem Link",0.49,"design"),93:("Spotify Premium Account 3M",1.79,"design"),68:("Notion Business 3M Coupon",0.72,"design"),94:("Microsoft Office 365 Plus 12M",0.79,"design"),54:("Duolingo Super 12M Coupon",0.69,"design"),91:("Kling Standard 660-1000 Credits 1M",5.99,"video"),103:("Veo3 Flow 45K Credits 25D Warranty",6.19,"video")}
def smf_order(pid,oid):
    req=urllib.request.Request("https://shop.smfollows.com/api/v1/orders/create",data=json.dumps({"product_id":int(pid),"quantity":1,"request_id":oid}).encode(),headers={"Authorization":f"Bearer {SMF_KEY}","Content-Type":"application/json","User-Agent":"Mozilla/5.0"},method="POST")
    return json.load(urllib.request.urlopen(req,timeout=60))
STARS={50:0.86,100:1.72,500:8.60}
pending={}
import datetime
def record_sale(o,price,cost=None):
    try: sales=json.load(open("sales.json"))
    except Exception: sales=[]
    sales.append({"oid":o.get("oid",""),"name":o.get("name",""),"price":price,"cost":cost,"profit":(round(price-cost,2) if cost is not None else None),"chat":o.get("chat"),"date":datetime.date.today().isoformat()})
    try: json.dump(sales,open("sales.json","w"))
    except Exception: pass
import os as _os
def load_users():
    try: return set(json.load(open("users.json")))
    except Exception: return set()
def save_user(uid):
    u=load_users()
    if uid not in u:
        u.add(uid)
        try: json.dump(list(u),open("users.json","w"))
        except Exception: pass
def handle(u):
    offset=u["update_id"]+1
    msg=u.get("message") or {}
    cb=u.get("callback_query") or {}
    try:
        _chat=(msg.get("chat") or (cb.get("message") or {}).get("chat") or {})
        _from=(msg.get("from") or cb.get("from") or {})
        if _chat.get("type")=="private" and _from.get("id"): save_user(_from["id"])
    except Exception: pass
    if cb:
        data=cb["data"]; chat=cb["message"]["chat"]["id"]; user=cb["from"]
        if data.startswith("cat:"):
            cat=data[4:]; items=[]
            pass
            if cat=="all":
                for x in products(): items.append((x["name"],SELL[x["id"]],f"buy:{x['id']}"))
                for pid,(n,pr,c) in SMF.items(): items.append((n,pr,f"sbuy:{pid}"))
                for q,pr in STARS.items(): items.append((f"⭐ Telegram Stars {q}",pr,f"tbuy:{q}"))
            else:
                for pid,(n,pr,c) in SMF.items():
                    if c==cat: items.append((n,pr,f"sbuy:{pid}"))
                for x in products():
                    if cat in x["name"].lower(): items.append((x["name"],SELL[x["id"]],f"buy:{x['id']}"))
                if cat=="telegram":
                    for q,pr in STARS.items(): items.append((f"⭐ Telegram Stars {q}",pr,f"tbuy:{q}"))
            kb=[[{"text":f"{n[:38]} - ${pr:.2f} ✅","callback_data":cb2,"style":"success"}] for n,pr,cb2 in items[:60]]
            kb.append([{"text":"⬅️ Back","callback_data":"cat:all"}])
            tg("sendMessage",{"chat_id":chat,"text":"✨ Choose a product","reply_markup":{"inline_keyboard":kb}})
        elif data.startswith("tbuy:"):
            q=int(data[5:]); price=STARS[q]; n=f"⭐ Telegram Stars {q}"
            oid=str(uuid.uuid4())[:8]; pending[oid]={"pid":q,"chat":chat,"oid":oid,"name":n,"status":"Waiting payment","supplier":"stars","user":user.get("username",""),"price":price,"cost":None}
            tg("sendMessage",{"chat_id":chat,"text":f"{n}\nPrice: ${price:.2f}\nPayment details: ask support @JLX1290\nThen send payment screenshot + your Telegram @username here.\nOrder ID: {oid}\nSupport: @JLX1290"})
            if ADMIN_ID: tg("sendMessage",{"chat_id":ADMIN_ID,"text":f"New order {oid}: {n} ${price:.2f} from @{user.get('username','')} (manual Stars delivery)","reply_markup":{"inline_keyboard":[[{"text":"Approve & Deliver","callback_data":f"approve:{oid}"},{"text":"Reject","callback_data":f"reject:{oid}"}]]}})
        elif data.startswith("sbuy:"):
            pid=int(data[5:]); n,price,c=SMF[pid]
            oid=str(uuid.uuid4())[:8]; pending[oid]={"pid":pid,"chat":chat,"oid":oid,"name":n,"status":"Waiting payment","supplier":"smf","price":price,"cost":None}
            tg("sendMessage",{"chat_id":chat,"text":f"{n}\nPrice: ${price:.2f}\nPayment details: ask support @JLX1290\nThen send payment screenshot here.\nOrder ID: {oid}\nSupport: @JLX1290"})
            if ADMIN_ID: tg("sendMessage",{"chat_id":ADMIN_ID,"text":f"New order {oid}: {n} ${price:.2f} from @{user.get('username','')}","reply_markup":{"inline_keyboard":[[{"text":"Approve & Deliver","callback_data":f"approve:{oid}"},{"text":"Reject","callback_data":f"reject:{oid}"}]]}})
        elif data.startswith("rbuy:"):
            pid=data[5:]; xs=[y for y in rn_products() if str(y["productId"])==pid]; x=xs[0] if xs else {"name":"Out of stock","price":0}; price=round(float(x["price"])*1.2,2)
            oid=str(uuid.uuid4())[:8]; pending[oid]={"pid":pid,"chat":chat,"oid":oid,"name":x["name"],"status":"Waiting payment","supplier":"renqis"}
            tg("sendMessage",{"chat_id":chat,"text":f"{x['name']}\nPrice: ${price:.2f}\nPayment details: ask support @JLX1290\nThen send payment screenshot here.\nOrder ID: {oid}\nSupport: @JLX1290"})
            if ADMIN_ID: tg("sendMessage",{"chat_id":ADMIN_ID,"text":f"New order {oid}: {x['name']} ${price:.2f} from @{user.get('username','')}","reply_markup":{"inline_keyboard":[[{"text":"Approve & Deliver","callback_data":f"approve:{oid}"},{"text":"Reject","callback_data":f"reject:{oid}"}]]}})
        elif data.startswith("buy:"):
            pid=data[4:]; ps=[x for x in products() if x["id"]==pid]; p=ps[0] if ps else {"name":"Out of stock"}
            oid=str(uuid.uuid4())[:8]; pending[oid]={"pid":pid,"chat":chat,"user":user.get("username",""),"oid":oid,"name":p["name"],"status":"Waiting payment","price":SELL[pid],"cost":p.get("unit_price")}
            tg("sendMessage",{"chat_id":chat,"text":f"{p['name']}\nPrice: ${SELL[pid]:.2f}\nPayment details: ask support @JLX1290\nThen send payment screenshot here.\nOrder ID: {oid}\nSupport: @JLX1290"})
            if ADMIN_ID: tg("sendMessage",{"chat_id":ADMIN_ID,"text":f"New order {oid}: {p['name']} ${SELL[pid]:.2f} from @{user.get('username','')}" ,"reply_markup":{"inline_keyboard":[[{"text":"Approve & Deliver","callback_data":f"approve:{oid}"},{"text":"Reject","callback_data":f"reject:{oid}"}]]}})
        elif data.startswith("approve:") and user["id"]==ADMIN_ID:
            oid=data[8:]; o=pending.get(oid)
            if o:
                if o.get("supplier")=="stars":
                    tg("sendMessage",{"chat_id":o["chat"],"text":f"Payment confirmed ✅\nYour {o['name']} will be sent to your @username shortly."})
                    tg("sendMessage",{"chat_id":ADMIN_ID,"text":f"MANUAL: send {o['pid']} Stars to buyer @{o.get('user','')} order {oid} via TgSuperstars."})
                elif o.get("supplier")=="smf":
                    r=smf_order(o["pid"],oid); val=r.get("delivered_info") or "\n".join(r.get("delivered_items",[])) or str(r)
                    tg("sendMessage",{"chat_id":o["chat"],"text":"Delivered:\n\n"+str(val)[:3500]})
                elif o.get("supplier")=="renqis":
                    req=urllib.request.Request("https://api.renqis.online/api/reseller/v1/orders",data=json.dumps({"productId":int(o["pid"]),"quantity":1}).encode(),headers={"X-API-Key":RN_KEY,"Content-Type":"application/json","X-Idempotency-Key":oid,"User-Agent":"Mozilla/5.0"},method="POST")
                    r=json.load(urllib.request.urlopen(req,timeout=30)); val=r.get("order",{}).get("value","")
                    tg("sendMessage",{"chat_id":o["chat"],"text":"Delivered:\n\n"+str(val)[:3500]})
                else:
                    r=tv("/v1/orders","POST",{"product_id":o["pid"],"quantity":1},idem=oid)
                    items=r.get("order",{}).get("items",[]); tg("sendMessage",{"chat_id":o["chat"],"text":"Delivered:\n\n"+"\n\n".join(items)[:3500]})
                record_sale(o,o.get("price",0),o.get("cost")); tg("sendMessage",{"chat_id":ADMIN_ID,"text":f"Order {oid} delivered."})
        tg("answerCallbackQuery",{"callback_query_id":cb["id"]})
    elif msg.get("text","").startswith("/start buy_"):
        param=msg["text"].split("buy_",1)[1].strip(); cid=msg["chat"]["id"]
        if param.startswith("smf") and int(param[3:]) in SMF:
            pid=int(param[3:]); n,pr,c=SMF[pid]
            tg("sendMessage",{"chat_id":cid,"text":f"✨ {n}\n💵 Price: ${pr:.2f}\n⚡ Instant delivery after payment","reply_markup":{"inline_keyboard":[[{"text":"🛒 Buy now","callback_data":f"sbuy:{pid}","style":"success"}]]}})
        elif param in SELL:
            ps=[x for x in products() if x["id"]==param]; n=ps[0]["name"] if ps else param; pr=SELL[param]
            tg("sendMessage",{"chat_id":cid,"text":f"✨ {n}\n💵 Price: ${pr:.2f}\n⚡ Instant delivery after payment","reply_markup":{"inline_keyboard":[[{"text":"🛒 Buy now","callback_data":f"buy:{param}","style":"success"}]]}})
    elif msg.get("text","").startswith(("/start","/menu","/products")) or msg.get("text")=="Menu" or msg.get("text") in ("🛒 Shop","🔥🛒 Shop","🛍️ Shop"):
        save_user(msg["from"]["id"])
        kb=[[{"text":"🤖 ChatGPT","callback_data":"cat:chatgpt"},{"text":"✨ Gemini","callback_data":"cat:gemini"},{"text":"⚡ Grok","callback_data":"cat:grok"}],[{"text":"💻 Codex API","callback_data":"cat:codex"},{"text":"🧠 Claude","callback_data":"cat:claude"},{"text":"🎬 Video AI","callback_data":"cat:video"}],[{"text":"🎨 Design","callback_data":"cat:design"},{"text":"🛡️ VPN","callback_data":"cat:vpn"},{"text":"✂️ CapCut","callback_data":"cat:capcut"}],[{"text":"⭐ Telegram Stars","callback_data":"cat:telegram"},{"text":"🔍 Search","callback_data":"cat:all"},{"text":"🛍️ All items","callback_data":"cat:all"}]]
        tg("sendMessage",{"chat_id":msg["chat"]["id"],"text":"🚀 Welcome to NexAI Store\nAI tools at low prices.\nDelivery after payment is confirmed.\n\nChoose a product:","reply_markup":{"keyboard":[[{"text":"🛍️ Shop"},{"text":"💰 Wallet"}],[{"text":"📦 Orders"},{"text":"👤 Profile"}],[{"text":"📞 Contact"},{"text":"🌐 Language"}],[{"text":"💱 Currency"}],[{"text":"🎁 Refer & Earn"},{"text":"🔗 API"}]],"resize_keyboard":True}})
        tg("sendMessage",{"chat_id":msg["chat"]["id"],"text":"Products:","reply_markup":{"inline_keyboard":kb}})
    elif msg.get("text") in ("💰 Wallet","📦 Orders","👤 Profile","📞 Contact","🌐 Language","💱 Currency","🎁 Refer & Earn","🔗 API","/wallet","/orders","/profile","/contact","/refer","/cancel","/admin"):
        u=msg["from"]; t={"/wallet":"💰 Wallet","/orders":"📦 Orders","/profile":"👤 Profile","/contact":"📞 Contact","/refer":"🎁 Refer & Earn"}.get(msg["text"],msg["text"]); cid=msg["chat"]["id"]
        mine=[o for o in pending.values() if o["chat"]==cid]
        if t=="/cancel": txt="Cancelled."
        elif t=="/admin": txt="Admin Panel\n/postall - post products to channel\n/post - test post" if u["id"]==ADMIN_ID else "Admin only."
        elif t=="💰 Wallet": txt="💰 Wallet\nBalance: $0.00\n\nPayment details: ask support @JLX1290\n\nSend payment screenshot after paying."
        elif t=="📦 Orders": txt="📦 Orders\n"+("\n".join(f"{o['oid']}: {o['name']} - {o['status']}" for o in mine) if mine else "No orders yet. Tap 🛍️ Shop to buy.")
        elif t=="👤 Profile": txt=f"👤 Profile\nName: {u.get('first_name','')}\nUsername: @{u.get('username','-')}\nID: {u['id']}\nOrders: {len(mine)}"
        elif t=="📞 Contact": txt="📞 Contact\nSupport: @JLX1290\nChannel: t.me/NexAIHubStore"
        elif t=="🌐 Language": txt="🌐 Language\nEnglish"
        elif t=="💱 Currency": txt="💱 Currency\nUSD / USDT"
        elif t=="🎁 Refer & Earn": txt=f"🎁 Refer & Earn\nYour link:\nhttps://t.me/NexAIHubStoreBot?start=ref{u['id']}\nShare it with friends."
        else: txt="🔗 API\nAPI access for resellers.\nContact support: @JLX1290"
        tg("sendMessage",{"chat_id":cid,"text":txt})
    elif msg.get("text")=="/stats" and msg["from"]["id"]==ADMIN_ID:
        try: sales=json.load(open("sales.json"))
        except Exception: sales=[]
        today=datetime.date.today().isoformat(); month=today[:7]
        def agg(rows): return len(rows),sum(r["price"] for r in rows),sum(r["profit"] or 0 for r in rows)
        dc,ds,dp=agg([r for r in sales if r["date"]==today]); mc,ms,mp=agg([r for r in sales if r["date"].startswith(month)]); tc,ts,tp=agg(sales)
        customers=len(set(r["chat"] for r in sales)); users=len(load_users())
        tg("sendMessage",{"chat_id":msg["chat"]["id"],"text":f"📊 NexAI Stats\n\nToday: {dc} orders, sales ${ds:.2f}, profit ${dp:.2f}\nThis month: {mc} orders, sales ${ms:.2f}, profit ${mp:.2f}\nAll time: {tc} orders, sales ${ts:.2f}, profit ${tp:.2f}\nCustomers: {customers}\nBot users: {users}\nPending orders: {len(pending)}"})
    elif msg.get("text")=="/cleanup" and msg["from"]["id"]==ADMIN_ID:
        for mid in [25,27,29,31,33,35,37,39]:
            tg("deleteMessage",{"chat_id":"@NexAIHubStore","message_id":mid})
        tg("sendMessage",{"chat_id":msg["chat"]["id"],"text":"✅ Duplicate post 8 ain kala bn."})
    elif msg.get("text")=="/postall" and msg["from"]["id"]==ADMIN_ID:
        count=0
        for x in products():
            pr=SELL[x["id"]]; st=int(x.get("stock") or 0)
            kb=[[{"text":"🛒 Buy now","url":f"https://t.me/NexAIHubStoreBot?start=buy_{x['id']}","style":"success"}],[{"text":"🛍️ Open item","url":f"https://t.me/NexAIHubStoreBot?start=buy_{x['id']}","style":"success"}]]
            broadcast(f"🔥 Restocked!\n\n✨ {x['name']}\n📦 Current stock: {st}\n💵 Price: ${pr:.2f}\n\n⚡ Instant delivery after payment\n🎟️ Limited stock available\n\n🛡️ All links are checked before delivery.",kb); count+=1; time.sleep(1)
        try:
            req=urllib.request.Request("https://shop.smfollows.com/api/v1/products",headers={"Authorization":f"Bearer {SMF_KEY}","User-Agent":"Mozilla/5.0"})
            data=json.load(urllib.request.urlopen(req,timeout=60)); items=data if isinstance(data,list) else data.get("products",data.get("data",[]))
            for x in items:
                pid=int(x.get("id") or x.get("product_id") or 0); st=int(x.get("stock") or 0)
                if pid in SMF and st>0:
                    n,pr,c=SMF[pid]
                    kb=[[{"text":"🛒 Buy now","url":f"https://t.me/NexAIHubStoreBot?start=buy_smf{pid}","style":"success"}],[{"text":"🛍️ Open item","url":f"https://t.me/NexAIHubStoreBot?start=buy_smf{pid}","style":"success"}]]
                    broadcast(f"🔥 Restocked!\n\n✨ {n}\n📦 Current stock: {st}\n💵 Price: ${pr:.2f}\n\n⚡ Instant delivery after payment\n🎟️ Limited stock available\n\n🛡️ All links are checked before delivery.",kb); count+=1; time.sleep(1)
        except Exception as e: print("postall smf",e)
        tg("sendMessage",{"chat_id":msg["chat"]["id"],"text":f"✅ {count} product posts channel ekata damma bn."})
    elif msg.get("text")=="/post" and msg["from"]["id"]==ADMIN_ID:
        kb=[[{"text":"🛒 Buy now","url":"https://t.me/NexAIHubStoreBot","style":"success"}],[{"text":"🛍️ Open item","url":"https://t.me/NexAIHubStoreBot","style":"success"}]]
        tg("sendMessage",{"chat_id":"@NexAIHubStore","text":"🔥 Restocked!\n\n✨ Gemini Plus 12M\n📦 Current stock: available\n💵 Price: $1.98\n\n⚡ Instant delivery after payment\n🎟️ Limited stock available\n\n🛡️ All links are checked before delivery.","reply_markup":{"inline_keyboard":kb}})
    elif msg.get("text") in ("💬 Support","💎💬 Support","/support"):
        tg("sendMessage",{"chat_id":msg["chat"]["id"],"text":"Support: @JLX1290\nChannel: t.me/NexAIHubStore"})
    elif msg.get("photo") and ADMIN_ID:
        tg("forwardMessage",{"chat_id":ADMIN_ID,"from_chat_id":msg["chat"]["id"],"message_id":msg["message_id"]})

def broadcast(text,kb,dm=False):
    tg("sendMessage",{"chat_id":"@NexAIHubStore","text":text,"reply_markup":{"inline_keyboard":kb}})
    if dm:
        # Restock DM to everyone who started the bot, like the friend's store bot.
        # /postall stays channel-only so users never get 46 DMs at once.
        recipients=load_users()
        if ADMIN_ID: recipients.add(ADMIN_ID)
        for uid in recipients:
            tg("sendMessage",{"chat_id":uid,"text":text,"reply_markup":{"inline_keyboard":kb}})
            time.sleep(0.05)
def restock_loop():
    prev={}; last_post={}  # per-product cooldown so one item cannot post every 10 minutes
    while True:
        try:
            cur={}
            for x in tv("/v1/products")["products"]:
                if x["id"] in SELL:
                    st=int(x.get("stock") or 0); cur[x["id"]]=st
                    if x["id"] in prev and st>prev[x["id"]] and time.time()-last_post.get(x["id"],0)>=3600:
                        last_post[x["id"]]=time.time()
                        kb=[[{"text":"🛒 Buy now","url":f"https://t.me/NexAIHubStoreBot?start=buy_{x['id']}","style":"success"}],[{"text":"🛍️ Open item","url":f"https://t.me/NexAIHubStoreBot?start=buy_{x['id']}","style":"success"}]]
                        added=f"➕ Added: {st-prev[x['id']]}\n"
                        broadcast(f"🔥 Restocked!\n\n✨ {x['name']}\n{added}📦 Current stock: {st}\n💵 Price: ${SELL[x['id']]:.2f}\n\n⚡ Instant delivery after payment\n🎟️ Limited stock available\n\n🛡️ All links are checked before delivery.",kb,dm=True)
            try:
                req=urllib.request.Request("https://shop.smfollows.com/api/v1/products",headers={"Authorization":f"Bearer {SMF_KEY}","User-Agent":"Mozilla/5.0"})
                data=json.load(urllib.request.urlopen(req,timeout=60))
                items=data if isinstance(data,list) else data.get("products",data.get("data",[]))
                for x in items:
                    pid=int(x.get("id") or x.get("product_id") or 0)
                    if pid in SMF:
                        st=int(x.get("stock") or 0); key=f"smf{pid}"; cur[key]=st
                        if key in prev and st>prev[key] and time.time()-last_post.get(key,0)>=10800:
                            last_post[key]=time.time()
                            n,pr,c=SMF[pid]
                            kb=[[{"text":"🛒 Buy now","url":f"https://t.me/NexAIHubStoreBot?start=buy_smf{pid}","style":"success"}],[{"text":"🛍️ Open item","url":f"https://t.me/NexAIHubStoreBot?start=buy_smf{pid}","style":"success"}]]
                            added=f"➕ Added: {st-prev[key]}\n" if prev[key]>0 else ""
                            broadcast(f"🔥 Restocked!\n\n✨ {n}\n{added}📦 Current stock: {st}\n💵 Price: ${pr:.2f}\n\n⚡ Instant delivery after payment\n🎟️ Limited stock available\n\n🛡️ All links are checked before delivery.",kb)
            except Exception as e: print("smf restock error",e)
            prev=cur
        except Exception as e: print("restock error",e)
        time.sleep(600)
def main():
    try: tg("setChatMenuButton",{"menu_button":{"type":"commands"}}); tg("setChatDescription",{"chat_id":"@NexAIHubStore","description":"NexAI Hub Store - ChatGPT Plus, Gemini Plus, CapCut Pro, Claude API, Canva Pro, Spotify Premium, VPN and AI tools. Instant delivery. Order: @NexAIHubStoreBot"}); tg("setMyDescription",{"description":"NexAI Hub Store - Buy ChatGPT Plus, Gemini Plus, CapCut Pro, Claude API, Canva Pro, Spotify Premium, VPN and AI tools. Instant delivery after payment. Cheap digital subscriptions and premium accounts."}); tg("setMyShortDescription",{"short_description":"ChatGPT, Gemini, CapCut, Claude, Canva, Spotify - cheap AI tools, instant delivery"}); tg("setMyCommands",{"commands":[{"command":"start","description":"Start bot"},{"command":"products","description":"Show products"},{"command":"wallet","description":"Check balance"},{"command":"orders","description":"View your past orders"},{"command":"profile","description":"View your profile ID"},{"command":"contact","description":"Contact Admin"},{"command":"refer","description":"Refer & Earn"},{"command":"admin","description":"Admin Panel"},{"command":"cancel","description":"Cancel current step"}]})
    except: pass
    threading.Thread(target=restock_loop,daemon=True).start()
    offset=0
    while True:
        try: ups=tg("getUpdates",{"offset":offset,"timeout":25}).get("result",[])
        except Exception:
            import time; time.sleep(5); continue
        for u in ups:
            offset=u["update_id"]+1
            try: handle(u)
            except Exception as e: print("update error",e)
if __name__=="__main__": main()
