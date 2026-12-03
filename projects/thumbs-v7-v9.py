import json,subprocess,sys
V=sys.argv[1]
T={'pk':[['MENGAPA','w'],['ORANG PENDIAM','g'],['PALING','w'],['DITAKUTI','g']],'dk':[['DIAM','g'],['ADALAH','w'],['KEKUATAN','g']],
'cb':[['5 CARA','g',150],['BERSIKAP SAAT ANDA','w'],['DIREMEHKAN','g']],'tj':[['TENANG','g'],['ITU','w'],['JAWABAN','g']],
'bp':[['BERHENTI','g',150],['MEMIKIRKAN PENDAPAT','w'],['ORANG LAIN','g']],'bb':[['BIARKAN','g'],['MEREKA','w'],['BICARA','g']]}
SETS={'out-v9':(['pk','dk'],[(437836,.45,.25,.80),(436490,.55,.34,.80),(436955,.45,.30,.80),(437510,.5,.24,.80),(436033,.5,.24,.80)]),
'out-v8':(['cb','tj'],[(437887,.5,.25,.80),(438011,.5,.30,.80),(435615,.42,.30,.80),(437990,.44,.17,1.45),(436704,.40,.26,.80)]),
'out-v7':(['bp','bb'],[(436969,.42,.36,.80),(435870,.5,.25,.80),(436489,.42,.30,.85),(436322,.5,.33,.80),(435708,.5,.28,.95)])}
for d,(sets,imgs) in SETS.items():
    for n,(i,fx,fy,pw) in enumerate(imgs,1):
        for st in sets:
            spec={'mode':'wide','lines':T[st],'maxsize':110 if st=='pk' else 132,'bw':0.42,'focus':[fx,fy],'pw':max(pw,min(0.95,0.62/fx-0.05)),'edgefade':0.2,'fxpos':0.62,'shade':0.68,'s1':0.56}
            json.dump(spec,open('/home/user/work/bust/spec.json','w'))
            subprocess.run([V,'pipeline/thumb_statue.py',f'/home/user/work/hires/trim/{i}.jpg',f'{d}/thumb-{st}{n}.jpg','/home/user/work/bust/spec.json'],check=True,stdout=subprocess.DEVNULL)
    from PIL import Image
    s=Image.new('RGB',(1280,360*5))
    for n in range(1,6): s.paste(Image.open(f'{d}/thumb-{sets[0]}{n}.jpg').resize((640,360)),(0,(n-1)*360)); s.paste(Image.open(f'{d}/thumb-{sets[1]}{n}.jpg').resize((640,360)),(640,(n-1)*360))
    s.save(f'/home/user/work/bust/sheet-{d}.jpg',quality=82)
print('ok')
