#!/usr/bin/env python3
"""Compõe a camada do Figma (2 passes: fundo preto e branco) sobre a gravação.
uso: compose.py black.mp4 white.mp4 base.mp4|gray out.mp4 [--bw a-b,c-d] [--blur a-b] [--radio a-b,c-d]
"""
import sys, subprocess, numpy as np, argparse
p=argparse.ArgumentParser(); p.add_argument('black'); p.add_argument('white'); p.add_argument('base'); p.add_argument('out')
p.add_argument('--bw',default=''); p.add_argument('--blur',default=''); p.add_argument('--radio',default=''); p.add_argument('--offset',type=float,default=0.0)
p.add_argument('--dur',type=float,default=43.8)
a=p.parse_args()
W,H,FPS=720,1280,30
rng=lambda s:[tuple(map(float,x.split('-'))) for x in s.split(',') if x]
bw,blur,radio=rng(a.bw),rng(a.blur),rng(a.radio)
inside=lambda t,rs:any(x<=t<y for x,y in rs)
def reader(path,extra=[]):
    return subprocess.Popen(['ffmpeg','-v','error','-ss',str(extra[0]) if extra else '0','-i',path,'-t',str(a.dur),'-vf',f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
rb,rw=reader(a.black),reader(a.white)
gray = a.base=='gray'
rbase=None if gray else reader(a.base,[a.offset])
# blurred base for CTA: precompute per-frame via ffmpeg? do cheap box blur via downscale/upscale in numpy
def soft(img):
    small=img[::8,::8].astype(np.float32)
    k=np.ones(5)/5
    for ax in (0,1): small=np.apply_along_axis(lambda m:np.convolve(m,k,mode='same'),ax,small)
    return np.repeat(np.repeat(small,8,0),8,1)[:H,:W]*0.6
af=[]
if radio:
    expr='+'.join(f'between(t,{x},{y})' for x,y in radio)
# audio: radio = bandpass + leve saturação nos trechos
audio_src = None if gray else a.base
cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-']
if audio_src:
    cmd+=['-ss',str(a.offset),'-t',str(a.dur),'-i',audio_src]
    if radio:
        filt=(f"[1:a]asplit=2[c][r];[r]highpass=f=350,lowpass=f=3200,acompressor=threshold=0.1:ratio=6,volume=1.6[rr];"
              f"[c]volume='if({expr},0,1)':eval=frame[cc];[rr]volume='if({expr},1,0)':eval=frame[rr2];[cc][rr2]amix=inputs=2:normalize=0[aout]")
        cmd+=['-filter_complex',filt,'-map','0:v','-map','[aout]']
    else: cmd+=['-map','0:v','-map','1:a']
    cmd+=['-c:a','aac','-b:a','160k']
cmd+=['-c:v','libx264','-pix_fmt','yuv420p','-crf','19','-preset','medium','-movflags','+faststart',a.out]
w=subprocess.Popen(cmd,stdin=subprocess.PIPE)
n=W*H*3; i=0
while True:
    B=rb.stdout.read(n); Wt=rw.stdout.read(n)
    if len(B)<n or len(Wt)<n: break
    B=np.frombuffer(B,np.uint8).reshape(H,W,3).astype(np.float32); Wt=np.frombuffer(Wt,np.uint8).reshape(H,W,3).astype(np.float32)
    alpha=np.clip(1-(Wt-B).mean(2,keepdims=True)/255.0,0,1)
    alpha[alpha<0.02]=0
    fg=np.where(alpha>0,B/np.maximum(alpha,1e-3),0); fg=np.clip(fg,0,255)
    t=i/FPS
    if gray: base=np.full((H,W,3),58,np.float32)
    else:
        bb=rbase.stdout.read(n)
        base=np.frombuffer(bb,np.uint8).reshape(H,W,3).astype(np.float32) if len(bb)==n else np.zeros((H,W,3),np.float32)
        if inside(t,bw):
            l=(base@np.array([0.299,0.587,0.114],np.float32))[...,None]; base=np.repeat(np.clip((l-128)*1.15+128,0,255),3,2)
        if inside(t,blur): base=soft(base)
    out=fg*alpha+base*(1-alpha)
    w.stdin.write(out.astype(np.uint8).tobytes()); i+=1
w.stdin.close(); w.wait(); print('frames',i)
