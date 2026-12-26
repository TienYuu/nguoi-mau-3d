"""Giải tư thế: từ vị trí tay, chân, hướng thân ra góc xoay toàn cục của từng xương."""
import numpy as np
U=lambda v:v/(np.linalg.norm(v)+1e-12)
def frame(a,b):
    a=U(a); c=U(np.cross(a,b)); return np.stack([a,np.cross(c,a),c],1)
def rot(ax,deg):
    a=U(np.asarray(ax,float)); t=np.radians(deg); K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def euler(y=0,p=0,r=0): return rot([0,1,0],y)@rot([1,0,0],p)@rot([0,0,1],r)
def logm(R):
    c=np.clip((np.trace(R)-1)/2,-1,1); t=np.arccos(c)
    if t<1e-6: return np.zeros(3)
    if t>3.13:
        A=(R+np.eye(3))/2; i=np.argmax(np.diag(A)); return U(A[:,i])*t
    return t/(2*np.sin(t))*np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])
def slerp(A,B,t):
    w=logm(A.T@B); n=np.linalg.norm(w); return A if n<1e-9 else A@rot(w,np.degrees(n)*t)
def minrot(a,b):
    a,b=U(a),U(b); c=np.cross(a,b); s=np.linalg.norm(c); return np.eye(3) if s<1e-9 else rot(c,np.degrees(np.arctan2(s,a@b)))
def twist(R,ax):
    """Góc xoắn của R quanh trục ax (độ)."""
    w=logm(R); q=np.cos(np.linalg.norm(w)/2); n=np.linalg.norm(w); v=(w/n*np.sin(n/2)) if n>1e-9 else np.zeros(3)
    return np.degrees(2*np.arctan2(v@U(ax),q))
# Hình bàn tay: độ gập (gốc, giữa, ngọn) từng ngón trỏ..út, độ xoè, và ngón cái (khép vào lòng, gập)
TAY={'mo':dict(f=[(-16,-12,-8),(-18,-12,-8),(-18,-12,-8),(-16,-12,-8)],s=3.5,c=(14,-4)),
 'thu':dict(f=[(-6,2,0)]*4,s=2.5,c=(16,4)),
 'bat_tu':dict(f=[(-16,-12,-10),(38,82,48),(42,86,48),(44,84,46)],s=0,c=(-10,-14)),
 'vuot':dict(f=[(22,72,48),(24,74,48),(26,74,48),(28,72,48)],s=0,c=(26,24)),
 'ho':dict(f=[(-24,54,44),(-24,56,44),(-24,56,44),(-22,54,44)],s=7,c=(-6,22)),
 'moc':dict(f=[(62,34,18),(66,34,16),(68,34,16),(70,34,18)],s=-1.5,c=(40,14)),
 'nam':dict(f=[(52,72,42),(54,74,42),(56,74,42),(58,72,42)],s=0,c=(34,34)),
 'cao':dict(f=[(32,88,46),(34,90,46),(36,90,46),(38,88,46)],s=0,c=(38,40)),
 'dan':dict(f=[(20,46,26)]*4,s=5,c=(14,12)),
 'lu':dict(f=[(-14,-10,-8),(40,78,44),(42,80,44),(-10,-8,-6)],s=4,c=(-16,-14)),
 'gau':dict(f=[(48,60,40),(50,62,40),(52,62,40),(54,60,40)],s=0,c=(34,20)),
 'chim':dict(f=[(-26,-12,-8),(8,4,2),(8,4,2),(-24,-12,-8)],s=1.5,c=(-8,-14)),
 'nam_xa':dict(f=[(46,56,36),(48,58,36),(50,58,36),(50,58,36)],s=0,c=(30,30))}
def tron(a,b,t):
    A,B=TAY[a],TAY[b]; L=lambda x,y:(1-t)*np.asarray(x,float)+t*np.asarray(y,float); return dict(f=L(A['f'],B['f']),s=L(A['s'],B['s']),c=L(A['c'],B['c']))
# Tầm của từng đốt sống so với đốt dưới (độ): gập, ngửa, xoay một bên, nghiêng một bên. Tổng mỗi cột là tầm của cả vùng.
# Thắt lưng: gập cộng ngửa chừng 14 độ mỗi đốt, nghiêng 10, 10, 10, 6, 3 độ cả hai bên (Pearcy 1985, chụp X quang trên người sống); cách chia gập và ngửa ghi theo trí nhớ. Xoay: MRI trên người sống, PMC2223353.
# Lưng: gập cộng ngửa từng đốt theo CT trên người sống của Morita 2013 (tổng 31,7 độ), chia 60/40; xoay và nghiêng theo tỉ lệ White và Panjabi, tổng chỉnh theo người sống. Cổ: tỉ lệ White và Panjabi, tổng 50, 60, 80, 45 độ.
def _bang():
    T={f'L{k}':v for k,v in zip((5,4,3,2,1),((9,5,1.6,1.5),(13,2,1.7,3),(12,1,1.7,5),(10,3,1.4,5),(8,5,1.3,5)))}
    lung=dict(T12=(4.2,2,8),T11=(3.8,2,9),T10=(3.6,2,7),T9=(3.3,4,6),T8=(2.7,6,6),T7=(1.9,7,6),T6=(2.1,7,6),T5=(1.5,8,6),T4=(.9,8,6),T3=(1.2,8,5),T2=(2.6,8,6),T1=(3.9,9,5)); X,N=(sum(v[i] for v in lung.values()) for i in (1,2))
    T.update({b:(g*.6,g*.4,x*36/X,n*15/N) for b,(g,x,n) in lung.items()})
    co=dict(C7=(9,2,4),C6=(17,6,7),C5=(20,7,8),C4=(20,7,11),C3=(15,7,11),C2=(10,3,10),C1=(20,40,5),head=(25,5,5)); S=[sum(v[i] for v in co.values()) for i in range(3)]
    T.update({b:(g*50/S[0],g*60/S[0],x*80/S[1],n*45/S[2]) for b,(g,x,n) in co.items()}); return T
TAM_DOT=_bang()
def chia_dot(ds,ngua):
    """Phần góc cộng dồn tới từng đốt, theo ba trục (gập hoặc ngửa, xoay, nghiêng), và tầm của cả vùng."""
    T=np.cumsum([[TAM_DOT[d][i] for i in (int(ngua),2,3)] for d in ds],0); return dict(zip(ds,T/T[-1])),T[-1]
def di_theo(A,B,f):
    """Hướng nằm giữa A và B khi mỗi trục đã đi được phần f."""
    w=logm(A.T@B)*f; n=np.linalg.norm(w); return A if n<1e-9 else A@rot(w,np.degrees(n))
NGUA={'L':-1,'R':1}   # dấu của góc xoắn cẳng tay khi ngửa
class Rig:
    def __init__(s,n):
        s.n=n; s.h=n.head; s.par=n.par; s.b=n.bones; s.R={}
        for sd,sg in (('L',1),('R',-1)):
            h=s.h; r={}
            r['sh'],r['el'],r['wr']=h['upperarm01.'+sd],h['lowerarm01.'+sd],h['wrist.'+sd]
            r['u'],r['l']=U(r['el']-r['sh']),U(r['wr']-r['el']); r['n']=U(np.cross(r['u'],r['l']))
            r['L1'],r['L2']=np.linalg.norm(r['el']-r['sh']),np.linalg.norm(r['wr']-r['el'])
            r['f']=U(h['finger3-1.'+sd]-r['wr']); a=h['finger2-1.'+sd]-h['finger5-1.'+sd]; p=U(np.cross(r['f'],a))
            tip=n.tail['finger3-3.'+sd]-h['finger3-1.'+sd]
            if p@tip<0: p=-p
            r['p']=p; r['a']=U(a-r['f']*(a@r['f']))
            r['hip'],r['kn'],r['an']=h['upperleg01.'+sd],h['lowerleg01.'+sd],h['foot.'+sd]
            r['tu'],r['tl']=U(r['kn']-r['hip']),U(r['an']-r['kn']); r['T1'],r['T2']=np.linalg.norm(r['kn']-r['hip']),np.linalg.norm(r['an']-r['kn'])
            s.R[sd]=r
        s.thu_tu=[]; con=[b for b in s.b if s.par[b] is None]
        while con: b=con.pop(0); s.thu_tu.append(s.b.index(b)); con+=[c for c in s.b if s.par[c]==b]
        s.leg=np.mean([s.R[k]['T1']+s.R[k]['T2'] for k in 'LR'])
    def pos(s,G,P,b):
        q=s.par[b]; P[b]=P[q]+G[q]@(s.h[b]-s.h[q]); return P[b]
    @staticmethod
    def ik(a,t,l1,l2,k,het=155):
        """Khớp giữa của chuỗi hai xương. het: góc gập tối đa của khuỷu, gối."""
        d=t-a; D=np.linalg.norm(d); D2=np.clip(D,np.sqrt(l1*l1+l2*l2+2*l1*l2*np.cos(np.radians(het))),(l1+l2)*.9995); e=U(d); t=a+e*D2
        x=(l1*l1-l2*l2+D2*D2)/(2*D2); y=np.sqrt(max(l1*l1-x*x,0)); k=U(k-e*(k@e)); return a+e*x+k*y,t
    @staticmethod
    def _xoe(r,d,deg):
        q=U(d-r['p']*(d@r['p'])); w=r['f']*np.cos(np.radians(deg))+r['a']*np.sin(np.radians(deg)); return minrot(q,w)
    @staticmethod
    def nhip_vai(u):
        """Nhịp vai: giơ tay thì xương đòn nâng lên, xương bả vai ngửa theo; đưa tay ra trước, sang ngang thì vai trượt ra trước.
        u: hướng cánh tay trên so với ngực (x ra ngoài). Trả về độ nâng xương đòn, độ đưa ra trước, và phần nhịp vai đã đi (0..1).
        Ở cuối tầm: xương đòn nâng 12, lùi 16, tự xoay ngửa 31 độ; bả vai xoay lên 48, ngả sau 17 độ (số đo của Ludewig và cộng sự 2009, kéo dài tới lúc tay thẳng đứng, rồi chỉnh để bả vai trượt sát xương sườn)."""
        m=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)); e=np.degrees(np.arccos(np.clip(-u[1],-1,1))); k=m((e-25)/155); return 12*k,14*m((u[2]*.8-u[0]*.6+.05)/1.1)*(1-k)-16*k,k
    def tay(s,G,P,sd,q,Gc,nhip):
        """Đặt vai theo nhịp rồi giải khuỷu và cổ tay. Trả về vị trí khuỷu, cổ tay, khớp vai."""
        r=s.R[sd]; sg=1 if sd=='L' else -1; v=q.get('vai',(0,0)); k=nhip[2]; a=nhip[0]+v[0]*(1-.75*k if v[0]>0 else 1)  # vai: nâng, đưa ra trước (độ), cộng thêm vào nhịp
        ra=v[1]+nhip[1]; G['clavicle.'+sd]=Gc@rot([0,1,0],-sg*ra)@rot([0,0,1],sg*a)@rot(s.h['shoulder01.'+sd]-s.h['clavicle.'+sd],-sg*31*k); s.pos(G,P,'clavicle.'+sd)
        G['shoulder01.'+sd]=Gc@rot([0,1,0],-sg*(max(ra,0)*.8+min(ra,0)*.3+16*k))@rot([-sg*.57,0,.82],sg*(48*k+(a-nhip[0])*.35))@rot([.82,0,sg*.57],-17*k); s.pos(G,P,'shoulder01.'+sd); sh=s.pos(G,P,'upperarm01.'+sd)
        if 'wr' in q: el,wr=s.ik(sh,np.asarray(q['wr'],float),r['L1'],r['L2'],np.asarray(q['pole'],float))
        else:
            el=sh+U(q['u'])*r['L1']; wr=el+U(q['l'])*r['L2']
            if 'dich' in q:   # chỉnh vị trí cổ tay cho khớp tỉ lệ người mẫu
                w,tg,pl=q['dich']; mid=(sh+wr)/2; wr=wr*(1-w)+(sh+Gc@np.asarray(tg,float))*w; el,wr=s.ik(sh,wr,r['L1'],r['L2'],U(el-mid)*(1-w)+Gc@np.asarray(pl,float)*w)
        return el,wr,sh
    @staticmethod
    def canh_tay(r,q,Gv,sh,el,wr):
        """Hướng xương cánh tay trên và cẳng tay khi biết khuỷu, cổ tay. Gv: hướng bả vai."""
        u,l=U(el-sh),U(wr-el); cr=np.cross(u,l); w=np.clip((np.linalg.norm(cr)-.08)/.25,0,1); sw=minrot(Gv@r['u'],u)@Gv
        nn=U(cr)*w+(U(np.cross(U(wr-sh),-np.asarray(q['pole'],float))) if 'wr' in q else sw@r['n'])*(1-w)
        return u,l,sw,frame(u,nn)@frame(r['u'],r['n']).T,frame(l,nn)@frame(r['l'],r['n']).T
    @staticmethod
    def qua_sap(tw,sd):
        """Góc xoắn vượt tầm sấp ngửa (0: trong tầm). Tư thế nghỉ là ngón cái hướng ra trước, tức ở giữa."""
        k=NGUA[sd]; x=k*tw-3; return k*(max(x-85,0)+min(x+77,0))
    def bot_xoan(s,r,q,Gv,sh,el,wr,sd):
        """Cẳng tay chỉ sấp được 77 độ, ngửa 85 độ. Quá mức đó thì xoay cả cánh tay ở vai, khuỷu đi theo; tay càng thẳng càng xoay được nhiều."""
        H=frame(q['f'],q['p'])@frame(r['f'],r['p']).T; k0=np.asarray(q['pole'],float); d=U(wr-sh); ref=q.get('tw0',0)
        def thu(a):
            q['pole']=rot(d,a)@k0; e=s.ik(sh,wr,r['L1'],r['L2'],q['pole'])[0]; GL=s.canh_tay(r,q,Gv,sh,e,wr)[4]; tw=twist(GL.T@H,r['l']); return ref+(tw-ref+180)%360-180,e
        t0,_=thu(0)
        if not s.qua_sap(t0,sd): return el
        gap=np.degrees(np.arccos(np.clip(U(el-sh)@U(wr-el),-1,1))); m=np.clip((70-gap)/45,0,1); xa=35+70*m*m*(3-2*m); qua=lambda a: abs(s.qua_sap(thu(a)[0],sd)); g=1 if qua(5)<qua(0) else -1; a=0
        for _ in range(4): a=np.clip(a+qua(g*a),0,xa)
        return thu(g*a)[1]
    def cot_song(s,G,P,Gp,Gc,Gh):
        """Chia góc từ xương chậu tới ngực, từ ngực tới đầu cho từng đốt sống theo tầm thật của đốt đó."""
        from bo_xuong import LUNG,CO
        for ds in (LUNG,CO+['head']):
            A,B=(Gp,Gc) if ds is LUNG else (Gc,Gh); w=np.degrees(logm(A.T@B)); f,tam=chia_dot(ds,w[0]<0); v=np.clip(w,-tam,tam)
            if np.abs(v-w).max()>.01: B=A@rot(v,np.linalg.norm(v))   # quá tầm cột sống thì dừng ở hết tầm
            for b in ds: G[b]=di_theo(A,B,f[b]); s.pos(G,P,b)
            if ds is LUNG: Gh=B@Gc.T@Gh; Gc=B
        G['nguc']=Gc; s.pos(G,P,'nguc'); return Gc
    def solve(s,c):
        """c: pelvis (vị trí khớp gốc), Gp, Gc, Gh (đầu), L/R: {wr hoặc (u,l), pole, f, p, tay, vai, an, chan, goi}"""
        G,P={},{}; G['root']=c['Gp']; P['root']=np.asarray(c['pelvis'],float)
        Gc=s.cot_song(G,P,c['Gp'],c['Gc'],c['Gh'])
        for sd,sg in (('L',1),('R',-1)):
            r=s.R[sd]; q=c[sd]
            el,wr,sh=s.tay(G,P,sd,q,Gc,(0,0,0)); 
            for _ in range(2): el,wr,sh=s.tay(G,P,sd,q,Gc,s.nhip_vai(Gc.T@U(el-sh)*[sg,1,1]))
            Gv=G['shoulder01.'+sd]
            if 'wr' in q and 'co' not in q: el=s.bot_xoan(r,q,Gv,sh,el,wr,sd)
            u,l,sw,GU,GL=s.canh_tay(r,q,Gv,sh,el,wr)
            G['upperarm02.'+sd]=GU; G['upperarm01.'+sd]=slerp(sw,GU,.5); P['upperarm02.'+sd]=sh+u*np.linalg.norm(s.h['upperarm02.'+sd]-r['sh'])
            q['GL']=GL
            if 'co' in q: tw=q['co'][1]; H=GL@q['co'][0]@rot(r['l'],tw)   # bàn tay tính theo cẳng tay: (gập cổ tay, sấp ngửa)
            else:
                H=frame(q['f'],q['p'])@frame(r['f'],r['p']).T; tw=twist(GL.T@H,r['l'])
                ref=q.get('tw0',0); tw=ref+(tw-ref+180)%360-180; q['tw']=tw
                du=s.qua_sap(tw,sd)
                if 'wr' not in q and du:   # tay gần thẳng: phần sấp ngửa quá tầm cẳng tay do vai xoay, cả cánh tay lăn quanh trục
                    gap=np.degrees(np.arccos(np.clip(u@l,-1,1))); m=np.clip((70-gap)/45,0,1); a=np.sign(du)*min(abs(du),105*m*m*(3-2*m)); tw-=a; GU,GL=rot(u,a)@GU,rot(l,a)@GL; G['upperarm02.'+sd]=GU; G['upperarm01.'+sd]=slerp(sw,GU,.5); q['GL']=GL
            # sấp ngửa: chỏm quay xoay tại chỗ ở khuỷu, đầu dưới xương quay mang bàn tay lượn quanh xương trụ
            quay=el+GL@(s.h['lowerarm02.'+sd]-r['el']); GQ=rot(wr-quay,tw)@GL; tru=s.n.tru[sd]; GT=minrot(GL@(tru-r['el']),wr+GQ@(tru-r['wr'])-el)@GL
            G['lowerarm01.'+sd]=GT; G['lowerarm02.'+sd]=GQ; G['wrist.'+sd]=H; P['lowerarm01.'+sd]=el; P['lowerarm02.'+sd]=quay; P['wrist.'+sd]=wr
            t=q['tay']; t=TAY[t] if isinstance(t,str) else t
            for i in range(1,5): G[f'metacarpal{i}.{sd}']=H; s.pos(G,P,f'metacarpal{i}.{sd}')
            for i in range(4):
                nm=f'finger{i+2}-%d.{sd}'; b=[nm%k for k in (1,2,3)]; d=U(s.h[b[1]]-s.h[b[0]]); ax=U(np.cross(d,r['p'])); A=H@s._xoe(r,d,t['s']*(1.5-i))
                for k in range(3): A=A@rot(ax,t['f'][i][k]); G[b[k]]=A; s.pos(G,P,b[k])
            b=[f'finger1-{k}.{sd}' for k in (1,2,3)]; d=U(s.h[b[1]]-s.h[b[0]]); A=H@rot(np.cross(d,U(r['p']-r['a']*.6)),t['c'][0])
            ax=U(np.cross(d,U(-r['a']+.35*r['p'])))
            G[b[0]]=A; s.pos(G,P,b[0])
            for k in (1,2): A=A@rot(ax,t['c'][1]); G[b[k]]=A; s.pos(G,P,b[k])
            hp=s.pos(G,P,'upperleg01.'+sd)
            s.chan(G,P,sd,np.asarray(q['an'],float),q['chan'],np.asarray(q['goi'],float))
        return G,P
    def chan(s,G,P,sd,an,F,k):
        """Giải một chân: hông đã có trong G, P; an là vị trí cổ chân, F hướng bàn chân, k hướng đầu gối."""
        r=s.R[sd]; hp=P['upperleg01.'+sd]; kn,an=s.ik(hp,an,r['T1'],r['T2'],k); d=U(an-hp); u,l=U(kn-hp),U(an-kn); nn=U(np.cross(k,d))
        n0=np.array([1.,0,0]); GU=frame(u,nn)@frame(r['tu'],n0).T; GL=frame(l,nn)@frame(r['tl'],n0).T; sw=minrot(G['root']@r['tu'],u)@G['root']
        G['upperleg02.'+sd]=GU; G['upperleg01.'+sd]=slerp(sw,GU,.5); s.pos(G,P,'upperleg02.'+sd)
        tw=twist(GL.T@F,r['tl']); tw=(tw+180)%360-180
        G['lowerleg01.'+sd]=GL@rot(r['tl'],.2*tw); G['lowerleg02.'+sd]=GL@rot(r['tl'],.6*tw); G['foot.'+sd]=F
        P['lowerleg01.'+sd]=kn; P['lowerleg02.'+sd]=kn+l*np.linalg.norm(s.h['lowerleg02.'+sd]-r['kn']); P['foot.'+sd]=an
        # nhón gót: ngón chân vẫn áp sàn, khớp ngón gập lên tới 65 độ
        m=F@U((s.n.mui_nghi[sd]-s.h['toes.'+sd])*[1,0,1]); g=np.degrees(np.arcsin(np.clip(-m[1],-1,1))); s.pos({**G,'foot.'+sd:F},P,'toes.'+sd); g=np.clip(g,0,65)*np.clip((.09-P['toes.'+sd][1])/.04,0,1)
        G['toes.'+sd]=F@rot([1,0,0],-g)
    def fk(s,Q,R):
        """Từ góc xoay từng xương và vị trí khớp gốc ra hướng và vị trí toàn cục."""
        G,P={},{'root':np.asarray(R,float)}
        for i in s.thu_tu:
            b=s.b[i]; q=Q[i]; M=s.mat(q); a=s.par[b]; G[b]=M if a is None else G[a]@M
            if a is not None: s.pos(G,P,b)
        return G,P
    @staticmethod
    def mat(q):
        x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
    def local(s,G):
        Q=np.zeros((len(s.b),4))
        for i,b in enumerate(s.b):
            w=logm(G[b] if s.par[b] is None else G[s.par[b]].T@G[b]); n=np.linalg.norm(w); Q[i]=[0,0,0,1] if n<1e-9 else [*(w/n*np.sin(n/2)),np.cos(n/2)]
        return Q
