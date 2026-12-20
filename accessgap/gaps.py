"""AccessGap core: find where speech continued but signing did not.

Input is timed segments from two Sign-Speak endpoints:
  speech  = POST /audio/transcriptions  -> [{start,end,text}]
  signing = POST /sign/translations     -> [{start,end,text}]
Output is review flags, never a grade of an interpreter. A flag means
"a human should look here", because recognition can miss signing too.
"""
from dataclasses import dataclass

@dataclass
class Flag:
    kind: str; start: float; end: float; detail: str
    @property
    def seconds(self): return round(self.end-self.start,2)

def _norm(segs):
    out=[]
    for s in segs or []:
        a,b=float(s["start"]),float(s["end"])
        if b>a: out.append((a,b,str(s.get("text","")).strip()))
    return sorted(out)

def _merge(iv):
    m=[]
    for a,b in sorted(iv):
        if m and a<=m[-1][1]: m[-1]=(m[-1][0],max(m[-1][1],b))
        else: m.append((a,b))
    return m

def uncovered(speech, signing, grace=3.0, min_gap=3.0):
    """Speech intervals with no signing within `grace` seconds either side.
    Grace exists because interpreters lag speakers by design."""
    sp=_merge([(a,b) for a,b,_ in _norm(speech)])
    sg=_merge([(max(0,a-grace),b+grace) for a,b,_ in _norm(signing)])
    flags=[]
    for a,b in sp:
        cur=a
        for c,d in sg:
            if d<=cur or c>=b: continue
            if c>cur and c-cur>=min_gap: flags.append(Flag("no_signing_detected",cur,min(c,b),"Speech with no signing recognised nearby"))
            cur=max(cur,d)
            if cur>=b: break
        if b-cur>=min_gap: flags.append(Flag("no_signing_detected",cur,b,"Speech with no signing recognised nearby"))
    return flags

def segment_flags(speech, signing, grace=3.0, min_seconds=2.0, threshold=0.35):
    """The deployed UI rule, exactly as in app/public/index.html analyse().

    Flag a speech segment of at least `min_seconds` when signing (expanded
    by `grace` seconds on both sides) covers under `threshold` of it.
    This is what the live site shows; uncovered() below is a supplementary
    interval diagnostic for long continuous speech, not the UI flag.
    Returns dicts with start/end/text/covered, like the browser.
    """
    sg=[(max(0,a-grace),b+grace) for a,b,_ in _norm(signing)]
    out=[]
    for a,b,t in _norm(speech):
        h=sum(max(0.0,min(b,e)-max(a,c)) for c,e in sg)
        h=min(h,b-a)
        if b-a>=min_seconds and h/(b-a)<threshold:
            out.append({"start":a,"end":b,"text":t,"covered":round(h/(b-a),2)})
    return out

def coverage(speech, signing, grace=3.0):
    sp=_merge([(a,b) for a,b,_ in _norm(speech)]); sg=_merge([(max(0,a-grace),b+grace) for a,b,_ in _norm(signing)])
    total=sum(b-a for a,b in sp)
    if not total: return None
    hit=0.0
    for a,b in sp:
        for c,d in sg: hit+=max(0.0,min(b,d)-max(a,c))
    return round(min(1.0,hit/total),4)

def lag(speech, signing):
    """Median seconds from each speech segment start to next signing start."""
    sp=_norm(speech); sg=[a for a,_,_ in _norm(signing)]
    vals=[]
    for a,b,_ in sp:
        nxt=[s for s in sg if s>=a-1]
        if nxt and nxt[0]-a<=30: vals.append(nxt[0]-a)
    if not vals: return None
    vals.sort(); n=len(vals)
    return round(vals[n//2] if n%2 else (vals[n//2-1]+vals[n//2])/2,2)

def report(speech, signing):
    return {"speech_segments":len(_norm(speech)),"signing_segments":len(_norm(signing)),
            "coverage":coverage(speech,signing),"median_lag_s":lag(speech,signing),
            "flags":[f.__dict__|{"seconds":f.seconds} for f in uncovered(speech,signing)],
            "segment_flags":segment_flags(speech,signing),
            "note":"Flags are review cues, not a judgement of an interpreter. Recognition can miss signing."}
