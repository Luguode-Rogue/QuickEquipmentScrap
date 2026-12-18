from pathlib import Path
import json,zlib
mods=Path('../../mods')
out=Path('build')
cfg=Path('MCM/Config/FallUIConfirmBoxes')
ui=Path('Interface/ExamineConfirmMenu.swf')
def source(index,path):
    folder,=mods.glob(f'SO-界面_3-4-{index}Fall*')
    return (folder/path).read_bytes()
def le(n):return n.to_bytes(4,'little')
def enc(i):return bytes([i]) if i<128 else bytes([128+i%128])+enc(i>>7)
def once(data,old,new):
    if data.count(old)!=1:raise ValueError('FallUI 2.2.3 Horizon signature mismatch: '+old.hex())
    return data.replace(old,new)
h=bytes.fromhex
raw=source(3,ui)
d=zlib.decompress(raw[8:])
# Horizon ExamineConfirmMenu DoABC. Append constants without renumbering existing strings.
p=d.index(0,4100+4)+5
def read():
    global p
    v=s=0
    while True:
        b=d[p];p+=1;v|=(b&127)<<s;s+=7
        if b<128:return v
for _ in range(2):
    for i in range(1,read()):read()
size=8*(read()-1);p+=size
start=p
if read()!=2215:raise ValueError('Unexpected ABC string count')
for i in range(1,2215):
    size=read();p+=size
extra=b''.join(enc(len(x))+x for x in (b'WorkshopScrapEntity',b'bEquipmentScrap'))
d=d[:start]+enc(2217)+d[start+2:p]+extra+d[p:]
# Method 577: AutoAccept[type === WorkshopScrapEntity ? bEquipmentScrap : "b"+type]
# ifne skips pushstring/jump, jump skips original 8-byte concatenation.
branch=h('d0 66 9111 2c')+enc(2215)+h('14 070000 2c')+enc(2216)+h('10 080000')
old=h('12 150000 29 60 d004 66 a711 66 fb0b')
d=once(d,old+h('2c a804 d0 66 9111 a0 66 c411'),h('12 270000')+old[4:]+branch+h('2c a804 d0 66 9111 a0 66 c411'))
d=once(d,h('66 fa0b 12 560000 65 01'),h('66 fa0b 12 680000 65 01'))
d=once(d,h('c104 05 04 04 09 9b02 d03057'),h('c104 05 04 04 09 ad02 d03057'))
# Extend protected range and relocate catch handler.
d=once(d,h('47 01 8401 f401 f801 00 fd04'),h('47 01 8401 8602 8a02 00 fd04'))
d=once(d,h('bf14')+le(115154),h('bf14')+le(115154+len(extra)+len(branch)))
config=json.loads(source(1,cfg/'config.json'))
config['content'].append(dict(type='switcher',text='装备改造台一键拆解',help='开启后按拆解键立即拆解，无法撤销。仅影响装备改造台。',id='bEquipmentScrap:AutoAccept',valueOptions=dict(sourceType='ModSettingBool')))
settings=once(source(2,cfg/'settings.ini'),b'[AutoAccept]\r\n',b'[AutoAccept]\r\nbEquipmentScrap = 1\r\n')
for path,data in [(ui,raw[:4]+le(len(d)+8)+zlib.compress(d)),(cfg/'settings.ini',settings),(cfg/'config.json',json.dumps(config,ensure_ascii=False,indent=2).encode())]:
    (out/path).parent.mkdir(parents=True,exist_ok=True)
    (out/path).write_bytes(data)
