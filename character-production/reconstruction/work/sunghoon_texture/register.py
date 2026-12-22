import cv2, numpy as np, json, os
HERE=os.path.dirname(os.path.abspath(__file__))
ROOT=r"F:\jayhooncse"
FRONT=os.path.join(ROOT,r"character-production\flow-output\selected\sunghoon_front_approved.jpg")
CLOSE=os.path.join(ROOT,r"character-production\flow-output\selected\sunghoon_closeup_approved.jpg")
TX0,TY0,TX1,TY1=600,235,935,675; S=4.0
front=cv2.imread(FRONT); close=cv2.imread(CLOSE)
W=int((TX1-TX0)*S); H=int((TY1-TY0)*S)
Mf=np.array([[S,0,-TX0*S],[0,S,-TY0*S]],np.float64)
tpl=cv2.warpAffine(front,Mf,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
R=json.load(open(os.path.join(HERE,'rough_affine.json')))
A=np.array(R['affine_front_to_closeup'],np.float64)
warp=(np.vstack([A,[0,0,1]])@np.vstack([Mf,[0,0,1]]))[:2]
print('init warp',warp)
tg=cv2.cvtColor(tpl,cv2.COLOR_BGR2GRAY); cg=cv2.cvtColor(close,cv2.COLOR_BGR2GRAY)
for ds,iters in [(0.5,120),(1.0,200)]:
 tm=cv2.resize(tg,None,fx=ds,fy=ds,interpolation=cv2.INTER_AREA)
 w=warp.astype(np.float32).copy(); w[:,2]*=ds
 try:
  cc,w=cv2.findTransformECC(tm,cg,w,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,iters,1e-7),None,5)
  w[:,2]/=ds; warp=w; print('ds',ds,'cc',cc,'warp',warp)
 except cv2.error as e: print('ECC fail',ds,str(e)[:200])
Rinv=cv2.invertAffineTransform(warp)
cit=cv2.warpAffine(close,Rinv,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(30,20,30))
blend=cv2.addWeighted(tpl,0.5,cit,0.5,0)
# annotated grid on blend
ann=blend.copy()
for fx in range(610,930,20):
 X=int((fx-TX0)*S); cv2.line(ann,(X,0),(X,H-1),(0,255,255),1); cv2.putText(ann,str(fx),(X+3,22),cv2.FONT_HERSHEY_SIMPLEX,0.6,(0,255,255),2)
for fy in range(240,670,20):
 Y=int((fy-TY0)*S); cv2.line(ann,(0,Y),(W-1,Y),(0,255,255),1); cv2.putText(ann,str(fy),(3,Y-4),cv2.FONT_HERSHEY_SIMPLEX,0.6,(0,255,255),2)
for nm,im in [('reg_template',tpl),('reg_close_tpl',cit),('reg_blend',blend),('reg_grid',ann)]:
 cv2.imwrite(os.path.join(HERE,nm+'.png'),cv2.resize(im,(W//2,H//2),interpolation=cv2.INTER_AREA) if nm!='reg_grid' else im)
A_front=(np.vstack([warp,[0,0,1]])@np.linalg.inv(np.vstack([Mf,[0,0,1]])))[:2]
out={'template_bbox':[TX0,TY0,TX1,TY1],'template_scale':S,'template_size':[W,H],'warp_template_to_closeup':warp.tolist(),'affine_front_to_closeup':A_front.tolist()}
json.dump(out,open(os.path.join(HERE,'registration.json'),'w'),indent=2)
print('front->close',A_front)
