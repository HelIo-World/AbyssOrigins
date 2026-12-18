"""Isolated comparison only. The project sources are never edited here."""
def adapt(src,variant):
    if variant not in ('edge','near','lift','door','sight'):
        raise ValueError(variant)
    strength={
        'edge':(1.42,1.84,1.62),
        'near':(1.73,2.18,1.77),
        'lift':(1.93,2.25,1.97),
        'door':(1.70,2.02,1.75),
        'sight':(1.51,2.17,1.72)
    }[variant]
    formula="""        // Bring a long lens gently in before a turn can sweep it across
        // an aperture. Don't overwrite the user's saved distance or yaw.
        if(ground is FourthGround land){
            float s=land.Station;
            if(Abs(s-Descent.Hut)<12){
                var q=Descent.Inside(now.pivot,Descent.Hut,Descent.Door);
                float front=q.magnitude;
                float rear=(q-new Vector2(2.68f,6.95f)).magnitude;
                float l1=Lerp(FRONTf,range,SmoothStep(0,1,InverseLerp(.50f,1.90f,front)));
                float l2=Lerp(REARf,range,SmoothStep(0,1,InverseLerp(.58f,2.16f,rear)));
                relaxed=Min(relaxed,Min(l1,l2));
            }else if(Abs(s-Descent.Cave)<136){
                var strip=Descent.Cross(s);
                var p=now.pivot;
                float u=Sqrt(p.x*p.x+p.z*p.z)-strip.r;
                float gap=Min(u+strip.l,strip.h-u);
                relaxed=Min(relaxed,Lerp(SIDEf,range,SmoothStep(0,1,InverseLerp(1.02f,3.55f,gap))));
            }
        }
""".replace('FRONT',str(strength[0])).replace('REAR',str(strength[1])).replace('SIDE',str(strength[2]))
    marker='        float safe=Min(clear,relaxed);'
    assert marker in src
    src=src.replace(marker,formula+marker)
    if variant=='sight':
        marker='        float rate=safe>=arm?'
        assert marker in src
        src=src.replace(marker,"""        if(urgent&&ground is FourthGround roof&&Abs(roof.Station-Descent.Hut)<12){
            var d=Descent.Inside(now.pivot,Descent.Hut,Descent.Door);
            if(d.sqrMagnitude<1.44f)
                safe=Min(safe,Max(.65f,ahead+.055f));
        }
"""+marker)
    return src
