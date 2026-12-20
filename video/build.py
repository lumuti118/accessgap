#!/usr/bin/env python3
import json, textwrap
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
W,H=1280,720; OUT=Path('/tmp/ag'); OUT.mkdir(exist_ok=True)
BG=(11,18,32); INK=(238,243,251); MUT=(170,188,214); TEAL=(45,212,191); RED=(255,93,93); AMB=(251,191,36); CARD=(19,29,49); LINE=(52,72,105)
B='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; R='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def f(s,b=True): return ImageFont.truetype(B if b else R,s)
def wrap(d,t,font,maxw):
    words=t.split(); lines=[]; cur=''
    for w in words:
        x=(cur+' '+w).strip()
        if d.textlength(x,font=font)<=maxw: cur=x
        else: lines.append(cur); cur=w
    if cur: lines.append(cur)
    return lines
def text(d,x,y,t,size=36,color=INK,b=True,maxw=1080,lh=1.25):
    font=f(size,b)
    for p in t.split('\n'):
        for ln in (wrap(d,p,font,maxw) if p else ['']):
            d.text((x,y),ln,font=font,fill=color); y+=int(size*lh)
    return y
def card(name,tag,title,body,accent=TEAL,tsize=58,bsize=33):
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    d.rectangle([0,0,14,H],fill=accent)
    text(d,90,64,tag,22,accent,True,1100)
    y=text(d,90,112,title,tsize,INK,True,1100,1.12)
    y+=28
    for b in body:
        if isinstance(b,tuple):
            t,c,s=b; y=text(d,90,y,t,s,c,False,1080,1.3)+14
        else: y=text(d,90,y,b,bsize,MUT,False,1080,1.3)+14
    d.text((90,672),'AccessGap  ·  IRIS 5  ·  no sound needed — every spoken word is captioned',font=f(19,False),fill=(120,140,170))
    im.save(OUT/f'{name}.png')

card('01_title','ACCESSGAP · IRIS 5','The interpreter was there.\nThen the camera cut away.',
 [("We find the exact seconds where speech continued — and signing did not.",INK,36)],tsize=64)
card('02_problem','THE INVISIBLE FAILURE','The audio sounds complete.\nThat is the problem.',
 ["A signer gets cropped out, covered by a graphic, or dropped in a rebroadcast.",
  ("The hearing team hears nothing wrong. Every Deaf viewer misses the same sentence.",INK,34)],tsize=56)

# timeline from real data
D=json.load(open('/home/hatch/workspace/iris5/app/public/sample.json'))
def timeline(name,stage):
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im); d.rectangle([0,0,14,H],fill=TEAL)
    text(d,80,52,'2 · TWO TRACKS, ONE BROADCAST',22,TEAL)
    text(d,80,94,'What was said vs. what was signed',46,INK)
    x0,x1,dur=80,1200,32
    X=lambda s:x0+(x1-x0)*s/dur
    def track(y,label,segs,color,flag=None):
        text(d,x0,y-38,label,23,MUT)
        d.rounded_rectangle([x0,y,x1,y+54],10,fill=(8,13,24),outline=LINE,width=2)
        for s in segs:
            c=RED if (flag and abs(s['start']-flag)<.01 and stage>=2) else color
            d.rounded_rectangle([X(s['start']),y+8,max(X(s['end']),X(s['start'])+8),y+46],7,fill=c)
    track(225,'SPEECH · Sign-Speak asr.1',D['speech']['segments'],AMB,11.152)
    if stage>=1: track(365,'SIGNING · Sign-Speak iris.5.gaze',D['signing']['segments'],TEAL)
    for s in range(0,33,4):
        d.line([X(s),445,X(s),460],fill=LINE,width=2); d.text((X(s)-12,466),f'{s}s',font=f(19,False),fill=MUT)
    if stage>=2:
        d.rectangle([X(10.5),180,X(18),445],outline=RED,width=3)
        text(d,80,522,'Red = spoken, with no signing recognised nearby.',34,RED,True,1120)
        text(d,80,578,'71% of speech had signing nearby  ·  1 flagged gap  ·  91% IRIS confidence',28,INK,False,1120)
    else:
        text(d,80,540,'Same 32 seconds. Two independent transcripts.',32,MUT,False)
    im.save(OUT/f'{name}.png')
timeline('04_timeline_a',1); timeline('05_timeline_b',2)

card('06_missing','THE GAP','The sentence Deaf viewers\nnever got:',
 [("“Move to higher ground now. Do not drive through water on the road.”",RED,42),
  ("0:11.2 – 0:14.5  ·  spoken, not signed",INK,30),
  "Not a footnote. The life-safety instruction itself."],accent=RED,tsize=52)
card('07_how','HOW IT WORKS','Align. Allow for lag.\nFlag only real gaps.',
 [("1   asr.1 transcribes the speech, with timestamps.",INK,32),
  ("2   iris.5.gaze transcribes the signing, with timestamps.",INK,32),
  ("3   Interpreters lag by design — so 3 seconds of grace on both sides, before anything is flagged.",INK,32)],tsize=52)
card('08_human','A REVIEW QUEUE, NOT A VERDICT','A flag means:\na human should look here.',
 ["Never a grade of an interpreter.",
  ("Output: a timestamp, the missing sentence, and a fixable ticket — re-cut, restore the inset, or re-issue the warning.",INK,33)],tsize=54)
card('09_real','REAL API OUTPUT','Nothing here is faked.',
 ["Signer and voice generated with the same API (slg.3.md, tts.1) — no real person, no consent issue. Signer removed 10.5–18s to simulate the cut.",
  ("Errors included: IRIS read “town hall” where the script said “community hall”.",AMB,32)],tsize=56,bsize=31)
card('10_limits','HONEST LIMITS','What it cannot do yet',
 ["•  One signer in frame · ASL only today",
  "•  Recognition misses become false flags — that is why flags go to a human",
  "•  A signer who is present but tiny may read as absent",
  ("Arguably the right answer for a viewer, too.",TEAL,30)],tsize=56,bsize=30)
card('11_close','ACCESSGAP','Nobody checks afterwards.\nNow somebody can.',
 [("Paste a broadcast. Get the missing seconds back.",INK,36)],tsize=60)

# broadcast frame + overlays
im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
text(d,60,28,'1 · THE BROADCAST',22,TEAL); text(d,330,28,'simulated flood warning · watch the signer',22,MUT,False)
im.save(OUT/'stage.png')
def overlay(name,status,color,note,caption=None,capcolor=INK):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([740,86,1220,300],16,fill=CARD+(255,),outline=color,width=4)
    text(d,772,116,status,38,color,True,420,1.15)
    text(d,772,205,note,25,MUT,False,415,1.3)
    d.rounded_rectangle([40,612,1240,704],12,fill=(0,0,0,255),outline=(RED if capcolor==RED else LINE),width=3)
    if caption:
        font=f(31,True); lines=wrap(d,caption,font,1140)
        y=612+(92-len(lines)*38)//2
        for ln in lines:
            d.text(((W-d.textlength(ln,font=font))/2,y),ln,font=font,fill=capcolor); y+=38
    else:
        t='[ no speech ]'; d.text(((W-d.textlength(t,font=f(26,False)))/2,642),t,font=f(26,False),fill=MUT)
    im.save(OUT/f'{name}.png')
C1='Attention, this is a flood warning for the river district. Please listen carefully.'
C2='Move to higher ground now. Do not drive through water on the road.'
C3='Shelters are open at the community hall and the high school. Bring medicine and identification.'
overlay('ov_vis','SIGNER\nVISIBLE',TEAL,'Signing in frame.')
overlay('ov_c1','SIGNER\nVISIBLE',TEAL,'Signing in frame.',C1)
overlay('ov_gone','SIGNER\nGONE',RED,'Camera cut at 10.5s.')
overlay('ov_c2','SIGNER\nGONE',RED,'The voice keeps going.',C2,RED)
overlay('ov_back','SIGNER\nBACK',TEAL,'Signing resumes.')
overlay('ov_c3','SIGNER\nBACK',TEAL,'Signing resumes.',C3)
print('cards ok')
