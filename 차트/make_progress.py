import json, os, cairosvg
D=os.path.dirname(os.path.abspath(__file__))
d=json.load(open(os.path.join(D,'progress_data.json'),encoding='utf-8'))
pts=d['points']; cols=d['models']
panels=[('F1','F1 (%) — 종합 점수'),('P','정밀도 (%)'),('R','재현율 (%)'),('box','상자 적중 (%)')]
W,H=1600,1334; PW,PH=660,340; X0,Y0=90,200; GX,GY=760,450
FONT="Noto Sans CJK KR, Noto Sans CJK SC, sans-serif"; T1,T2,GRID='#1f2328','#6b7280','#e5e7eb'
xmax=7.0
# 점이 몰린 F1 오른쪽 구간의 이름표 위치 (dx, dy, 정렬)
FIX={('F1','4B 이어',5.28):(-14,-42,'start'),('F1','P2 팔A',5.5):(28,-32,'start'),('F1','P2 팔B',5.5):(38,-14,'start'),
 ('F1','4B U5b',5.28):(-6,46,'start'),('F1','2B U5b',5.75):(34,46,'start'),('F1','2B 합침',5):(-14,22,'end'),('F1','2B',5):(10,56,'start'),
 ('F1','2B 합침',6):(-10,32,'start'),('F1','4B 평균',6.45):(28,-36,'start'),('F1','2B 평균',6.8):(-20,24,'start'),('F1','4B',3.51):(-9,11,'end'),('F1','2B 이어',4):(-22,-10,'start'),('F1','2B',4):(-9,24,'end'),('F1','2B',4.72):(-12,14,'end')}
o=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">',f'<rect width="{W}" height="{H}" fill="#fff"/>',
 f'<text x="{X0-30}" y="52" font-size="30" font-weight="700" fill="{T1}">학습 전(0사이클)부터 사이클이 늘 때의 정확도 변화 (모델별)</text>',
 f'<text x="{X0-30}" y="88" font-size="17" fill="{T2}">가로축 = 누적 학습 사이클(서로 다른 학습 자료의 사이클을 이어서 더한 값) · 값 = 같은 검증 자료 val_clean 507조각</text>',
 f'<text x="{X0-30}" y="114" font-size="17" fill="{T2}">2B: 0~3 = PC 학습(3 = run6 실측), 4 = 엘리스 1판(build9), 5 = 엘리스 2판(build10) · 4B: build8 1.25 + build9 2.26 · 8B: build8 0.85</text>']
lx=X0-30
for m,c in cols.items():
    o.append(f'<line x1="{lx}" y1="150" x2="{lx+28}" y2="150" stroke="{c}" stroke-width="3"/><circle cx="{lx+14}" cy="150" r="5" fill="{c}" stroke="#fff" stroke-width="2"/><text x="{lx+36}" y="156" font-size="17" fill="{T1}">{m}</text>'); lx+=76+(38 if len(m)>2 else 0)
o.append(f'<line x1="{lx}" y1="150" x2="{lx+28}" y2="150" stroke="{T2}" stroke-width="2.5" stroke-dasharray="6 5"/><circle cx="{lx+14}" cy="150" r="5" fill="#fff" stroke="{T2}" stroke-width="2.5"/><text x="{lx+36}" y="156" font-size="17" fill="{T1}">추정</text>')
for i,(k,title) in enumerate(panels):
    px=X0+(i%2)*GX; py=Y0+(i//2)*GY
    o.append(f'<text x="{px}" y="{py-16}" font-size="20" font-weight="700" fill="{T1}">{title}</text>')
    vals=[p[k] for p in pts if p[k] is not None]
    lo=max(0,(min(vals)//10)*10-10); hi=min(100,(max(vals)//10)*10+10)
    sx=lambda e,px=px:px+e/xmax*PW; sy=lambda v,py=py,lo=lo,hi=hi:py+PH-(v-lo)/(hi-lo)*PH
    v=lo
    while v<=hi+0.01:
        o.append(f'<line x1="{px}" y1="{sy(v):.1f}" x2="{px+PW}" y2="{sy(v):.1f}" stroke="{GRID}"/><text x="{px-8}" y="{sy(v)+5:.1f}" font-size="14" fill="{T2}" text-anchor="end">{v:g}</text>'); v+=10
    for e in range(0,7):
        o.append(f'<text x="{sx(e):.1f}" y="{py+PH+22}" font-size="14" fill="{T2}" text-anchor="middle">{"학습 전" if e==0 else f"{e}사이클"}</text>')
    o.append(f'<line x1="{sx(3.5):.1f}" y1="{py}" x2="{sx(3.5):.1f}" y2="{py+PH}" stroke="#c4c9d0" stroke-dasharray="3 4"/><text x="{sx(3.5)-6:.1f}" y="{py+PH-8}" font-size="12" fill="{T2}" text-anchor="end">2B: PC</text><text x="{sx(3.5)+6:.1f}" y="{py+PH-8}" font-size="12" fill="{T2}">2B: 엘리스</text>')
    if k=='F1': o.append(f'<text x="{sx(6.62):.1f}" y="{py+PH+22}" font-size="14" fill="{T2}" text-anchor="middle">평균</text>')
    placed=[]
    z=sorted([(sy(p[k]),p['model'],p[k]) for p in pts if p['x']==0 and p[k] is not None])
    ys=[]
    for y,m,val in z:
        ty=y+5
        if ys and ty<ys[-1]+18: ty=ys[-1]+18
        ys.append(ty)
    for j in range(len(ys)-1,-1,-1):
        if ys[j]>py+PH-2: ys[j]=py+PH-2
        if j<len(ys)-1 and ys[j]>ys[j+1]-18: ys[j]=ys[j+1]-18
    for (y,m,val),ty in zip(z,ys):
        placed.append((sx(0)+14,ty-13,sx(0)+80,ty+2)); o.append(f'<text x="{sx(0)+14:.1f}" y="{ty:.1f}" font-size="14" font-weight="700" fill="{cols[m]}">{m} {val:.1f}</text>')
    for m,c in cols.items():
        s=sorted([p for p in pts if p['model']==m and p[k] is not None],key=lambda p:p['x'])
        for a,b in zip(s,s[1:]):
            dash=' stroke-dasharray="7 6"' if (a['est'] or b['est']) else ''
            o.append(f'<line x1="{sx(a["x"]):.1f}" y1="{sy(a[k]):.1f}" x2="{sx(b["x"]):.1f}" y2="{sy(b[k]):.1f}" stroke="{c}" stroke-width="2.5"{dash}/>')
    for p in pts:
        if p[k] is not None: placed.append((sx(p['x'])-7,sy(p[k])-7,sx(p['x'])+7,sy(p[k])+7))
    nh=lambda r:sum(1 for a in placed if not(r[2]<a[0] or r[0]>a[2] or r[3]<a[1] or r[1]>a[3]))
    hit=lambda r:any(not(r[2]<a[0] or r[0]>a[2] or r[3]<a[1] or r[1]>a[3]) for a in placed)
    for m,c in sorted(cols.items(),key=lambda mc:0 if mc[0] in ('2B 이어','2B 합침','4B 이어','P2 팔A','P2 팔B','4B U5b','2B U5b') else 1):
        s=sorted([p for p in pts if p['model']==m and p[k] is not None],key=lambda p:p['x'])
        for p in s:
            qx,qy=sx(p['x']),sy(p[k])
            if p['est']: o.append(f'<circle cx="{qx:.1f}" cy="{qy:.1f}" r="5.5" fill="#fff" stroke="{c}" stroke-width="2.5"/>')
            else: o.append(f'<circle cx="{qx:.1f}" cy="{qy:.1f}" r="6" fill="{c}" stroke="#fff" stroke-width="2"/>')
            if p['x']==0 or p.get('nolabel'): continue
            lab=f'{m} {p[k]:.1f}'+('(추정)' if p['est'] else '')
            wl=(92 if p['est'] else 58)+(26 if len(m)>2 else 0)
            cands=[(qx+9,qy-9,'start'),(qx-9,qy-9,'end'),(qx+9,qy+19,'start'),(qx-9,qy+19,'end'),(qx+9,qy-26,'start'),(qx-9,qy-26,'end'),(qx+9,qy+36,'start'),(qx-9,qy+36,'end'),(qx-wl/2,qy-14,'mid'),(qx-wl/2,qy+26,'mid'),(qx-wl/2,qy-31,'mid'),(qx-wl/2,qy+43,'mid')]
            if p.get('below') or (p['x']>5 and any(q['x']==p['x'] and q['model']!=m and q[k] is not None and q[k]>p[k] for q in pts)): cands=[c for c in cands if c[1]>qy]+[c for c in cands if c[1]<=qy]
            fix=FIX.get((k,m,p['x']))
            if fix: cands=[(qx+fix[0],qy+fix[1],fix[2])]
            best=None
            for tx,ty,anc in cands:
                l=tx if anc=='start' else (tx-wl if anc=='end' else tx)
                r=(l,ty-12,l+wl,ty+2); n=nh(r)
                if best is None or n<best[0]: best=(n,tx,ty,anc,r)
                if n==0: break
            n,tx,ty,anc,r=best
            if anc=='mid': tx=tx+wl/2; anc='middle'
            if fix and abs(fix[1])+abs(fix[0])>40: o.append(f'<line x1="{qx:.1f}" y1="{qy:.1f}" x2="{tx-3 if fix[0]>20 else tx+8:.1f}" y2="{ty-5 if fix[0]>20 else (ty+4 if fix[1]<0 else ty-13):.1f}" stroke="#9aa1ab" stroke-width="1"/>')
            placed.append(r); o.append(f'<text x="{tx:.1f}" y="{ty:.1f}" font-size="13" fill="{T1}" text-anchor="{anc}">{lab}</text>')
o.append(f'<text x="{X0-30}" y="{H-210}" font-size="15" fill="{T2}">※ 오른쪽 끝 \'평균\' = U5a와 U5b 가중치를 50:50으로 평균(추가 학습 없음, 가로 위치는 사이클이 아님). 4B 평균 76.2는 최종 모델(팀 도면 F1 79.8), 2B 평균 75.6은 미채택.</text>')
o.append(f'<text x="{X0-30}" y="{H-186}" font-size="15" fill="{T2}">※ \'4B U5b\'(5.28, F1 73.6)와 \'2B U5b\'(5.75, F1 71.0) = 2차 학습. 둘 다 불합격이라 채택하지 않음. 같은 방식으로 잰 U5a s1290은 4B 77.9, 2B 72.6.</text>')
o.append(f'<text x="{X0-30}" y="{H-162}" font-size="15" fill="{T2}">※ 갈색 \'4B 이어\' = 4B 3.28사이클(ep3638, F1 78.5)에서 기존 질문(힌트 없음)으로 build10 1사이클 학습(B4c10). F1 80.2로 4B 최고, 오진 28개, 합성 재현율 96.0.</text>')
o.append(f'<text x="{X0-30}" y="{H-138}" font-size="15" fill="{T2}">※ 분홍 \'2B 합침\' = 두 2B를 섞은 모델을 압축해 build10 1사이클(B2m3r, 5) → build11a 1사이클(U5a, 6, F1 74.5). 갈색 5.28 = 4B U5a(F1 77.1, 같은 방식으로 다시 잰 B4c10은 78.3). 5.5 = P2 비교(팔A 76.1, 팔B 75.6).</text>')
o.append(f'<text x="{X0-30}" y="{H-114}" font-size="15" fill="{T2}">※ 보라 \'2B 이어\' = PC run6(3사이클)에서 실제로 이어 학습한 엘리스 B2r6c(build10, 4사이클 지점으로 표시). 실제로 이어진 유일한 2B 갈래입니다.</text>')
o.append(f'<text x="{X0-30}" y="{H-90}" font-size="15" fill="{T2}">※ 2B 4.72사이클(엘리스 2판 0.72 지점)은 학습률이 아직 높은 중간 지점이라 \'결함 없음\' 쪽으로 치우쳐 재현율이 낮고(35.9), 1사이클 끝(5)에서 회복한 것으로 추정.</text>')
o.append(f'<text x="{X0-30}" y="{H-66}" font-size="15" fill="{T2}">※ 2B 1·2사이클은 PC 기록이 없어 추정(1 = 엘리스 B2r1 1사이클 값으로 대신, 2 = 1과 3의 중간값). 5사이클(엘리스 2판)은 실측.</text>')
o.append(f'<text x="{X0-30}" y="{H-42}" font-size="15" fill="{T2}">※ 실제로 엘리스 1판·2판은 PC 3사이클 모델에서 이어 학습한 것이 아니라 학습 전 기본 모델에서 새로 시작했습니다. 차트는 학습량 비교를 위해 이어 붙인 것입니다.</text>')
o.append(f'<text x="{X0-30}" y="{H-18}" font-size="15" fill="{T2}">※ 학습 전 8B 재현율 98.3은 거의 모든 조각을 결함으로 답한 결과(오진 374건). 2B 3사이클(run6)은 build6, 1판은 build9, 2판은 build10으로 자료가 서로 다릅니다.</text>')
o.append('</svg>')
svg='\n'.join(o); open(os.path.join(D,'사이클별_정확도_변화.svg'),'w',encoding='utf-8').write(svg)
cairosvg.svg2png(bytestring=svg.encode(),write_to=os.path.join(D,'사이클별_정확도_변화.png'),output_width=W*2,output_height=H*2)
print('ok')
