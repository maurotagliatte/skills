#!/usr/bin/env python3
"""Monta a base (cortes + enquadramento + áudio mixado) a partir do timeline.json do HyperFrames.
uso: montar_base.py timeline.json pasta_assets saida.mp4 [--radio 01=voz_radio.wav,03=voz_radio_climax.wav] [--musica arq --musvol 0.1]"""
import json,sys,subprocess,argparse
p=argparse.ArgumentParser(); p.add_argument('tl'); p.add_argument('assets'); p.add_argument('out')
p.add_argument('--radio',default=''); p.add_argument('--musica',default=''); p.add_argument('--musvol',type=float,default=0.10)
a=p.parse_args(); A=a.assets.rstrip('/')
d=json.load(open(a.tl)); total=d['total']; edl=d['edl']; enq=d['enquadramento']
starts=[e['t'] for e in d['eventos'] if e['tipo']=='corte']
assert len(starts)==len(edl),(len(starts),len(edl))
radio=dict(x.split('=') for x in a.radio.split(',') if x)
srcs=sorted({c['bruto'] for c in edl}); idx={s:i for i,s in enumerate(srcs)}
inputs=[]; 
for s in srcs: inputs+=['-i',f'{A}/{s}.mp4']
k=len(srcs); extra={}
for cid,f in radio.items(): extra[cid]=k; inputs+=['-i',f'{A}/{f}']; k+=1
S=720/1080; fv=[]; fa=[]
for i,c in enumerate(edl):
    t0=starts[i]; t1=starts[i+1] if i+1<len(edl) else total; dur=t1-t0
    e=enq.get(c['id'],{'tx':0,'ty':0,'sc':1}); sc=e['sc']; x=-e['tx']*S; y=-e['ty']*S
    si=idx[c['bruto']]; sin=c['source_in']
    fv.append(f"[{si}:v]trim=start={sin}:duration={dur},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={dur},trim=duration={dur},scale={round(720*sc/2)*2}:-2,crop=720:1280:{max(0,x):.1f}:{max(0,y):.1f},setsar=1,fps=30[v{i}]")
    if c['id'] in extra:
        fa.append(f"[{extra[c['id']]}:a]atrim=duration={dur},apad=whole_dur={dur},aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS[a{i}]")
    else:
        fa.append(f"[{si}:a]atrim=start={sin}:duration={dur},apad=whole_dur={dur},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.02,afade=t=out:st={max(0,dur-0.03):.3f}:d=0.03[a{i}]")
n=len(edl)
fg=';'.join(fv+fa)+';'+''.join(f'[v{i}][a{i}]' for i in range(n))+f'concat=n={n}:v=1:a=1[vb][voz]'
# sons
mix=['[voz]']; j=k
for s in d['sons']:
    if s['nome'].startswith('voz_'): continue
    inputs+=['-i',f"{A}/{s['nome']}.wav"]; ms=int(s['inicio']*1000)
    fg+=f";[{j}:a]aresample=48000,aformat=channel_layouts=stereo,volume={s['volume']},adelay={ms}|{ms}[s{j}]"; mix.append(f'[s{j}]'); j+=1
if a.musica:
    inputs+=['-i',a.musica]; fg+=f";[{j}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=duration={total},volume={a.musvol},afade=t=out:st={total-1.2}:d=1.2[mus]"; mix.append('[mus]'); j+=1
fg+=f";{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
cmd=['ffmpeg','-v','error','-y']+inputs+['-filter_complex',fg,'-map','[vb]','-map','[aout]','-t',str(total),'-c:v','libx264','-crf','18','-preset','fast','-c:a','aac','-b:a','192k',a.out]
subprocess.run(cmd,check=True); print('ok',total)
