# Tapa el logo viejo (estrella GR y chapa GRANALLADORAS ROCA) en las fotos. uso: sacar-logo-viejo.py <carpeta salida>. No pisa los originales.
import cv2,numpy as np,os,sys
F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'fotos-originales');O=sys.argv[1]
# (cx, cy, semiancho, semialto) de cada parche
P={'granalladora-de-canasto-tri-1':[(822,328,92,86),(1160,144,131,51)],
'granalladora-cilindros-gnc-garrafas-1':[(810,648,44,47),(1309,532,20,31),(1146,479,74,31)],
'granalladora-cilindros-gnc-garrafas-4':[(818,227,25,30),(1191,687,27,37),(892,737,25,25),[(1323,536),(1379,530),(1379,565),(1323,571)]],
'granalladora-cilindros-gnc-garrafas-2':[(467,517,64,27),(711,526,20,12)],
'granalladora-de-tubos-2':[(80,306,81,132)]}
SOMBRA={'granalladora-de-canasto-tri-1':55} # px en que se apaga la sombra que entra por arriba
rng=np.random.default_rng(1)
for n,ps in P.items():
    im=cv2.imread(f'{F}/{n}.webp').astype(np.float32);h,w=im.shape[:2];yy,xx=np.mgrid[:h,:w]
    for k0,q0 in enumerate(ps):
        m=np.zeros((h,w),np.uint8)
        if isinstance(q0,list):
            cv2.fillPoly(m,[np.array(q0,np.int32)],255);cx,cy=np.mean(q0,0);a=b=30
        else: cx,cy,a,b=q0;cv2.rectangle(m,(cx-a,cy-b),(cx+a,cy+b),255,-1)
        caja=m>0
        an=(cv2.dilate(m,np.ones((13,13),np.uint8))>0)&~caja
        X=lambda s:np.stack([np.ones(s.sum()),(xx[s]-cx)/a,(yy[s]-cy)/b,(xx[s]-cx)*(yy[s]-cy)/(a*b)],1)
        A,B=X(an),im[an];ok=np.ones(len(A),bool)
        for _ in range(6):
            c=np.linalg.lstsq(A[ok],B[ok],rcond=None)[0];r=np.abs(B-A@c).max(1);ok=r<max(8,2*np.median(r[ok]))
        sd=(B-A@c)[ok].std(0).mean();ru=cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype(np.float32),(0,0),1.1);ru*=sd/ru.std()*.8
        f=im.copy();f[caja]=X(caja)@c+ru[caja][:,None]
        if n in SOMBRA and k0==0:
            t=cy-b;xs=np.arange(cx-a,cx+a+1);fr=X(caja)@c;fr=fr.reshape(2*b+1,2*a+1,3)
            q=im[t-4:t-1,cx-a:cx+a+1].mean(0)/fr[0];T=SOMBRA[n]
            for i in range(2*b+1):
                u=min(1,i/T);k=(1-u)**2*(1+2*u);qq=cv2.GaussianBlur(q[None].astype(np.float32),(0,0),1+i*.35,borderType=cv2.BORDER_REPLICATE)[0]
                f[t+i,cx-a:cx+a+1]*=1+k*(qq-1)
        im=f
    cv2.imwrite(f'{O}/{n}.webp',np.clip(im,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,84])
