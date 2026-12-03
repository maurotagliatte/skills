# Receita de mix a -14 LUFS

As três referências medidas em 25/11 (Kallaway -14,1, Chase -14,4, Jared -14,9) e as quatro do `_kit` ficam em
-14 LUFS com a fala no quadro 0. É o nosso alvo.

## Dentro da página
- Voz = áudio da footage (`data-has-audio="true"`), volume 1.
- Música `data-volume` ≈ 0,11; SFX 0,35-0,55 (tabela em `sfx.md`).
- Silencie ou baixe a música por 0,5-1 s antes da frase-síntese, se houver uma.

## Depois do render
```bash
python3 -I <design-system>/scripts/masterizar.py <reel>/renders/draft.mp4 <reel>/renders/final.mp4
```
(`python3 -I -m estudio_ds.mix` não acha o pacote: o `-I` tira o cwd do `sys.path`; o `masterizar.py` põe a
própria pasta no path e sai com código 1 se ficar fora do alvo.) Use o `--tp` padrão (-1): o limitador já desconta a
margem do AAC. Com o limitador novo, `tp=-2` (receita antiga de A e C) leva o TP a -2,4/-2,7, perto demais do teto.
Cadeia: `highpass=f=80` → `acompressor=threshold=-20dB:ratio=3:attack=10:release=120:makeup=2` →
`loudnorm=I=-14:TP=-1:LRA=7` em 2 passes (o 1º mede, o 2º aplica com `measured_*` e `linear=true`) →
`alimiter` com teto `TP - 1,2 dB` (-2,2 dBFS), sem auto-level, ainda a 192 kHz → AAC 48 kHz.
O vídeo é copiado sem recodificar. `mix.medir()` confirma LUFS, LRA e true peak; se o TP final passar de -1, o teto
desce 0,5 dB e refaz (até 3 vezes). `teto=None` volta ao comportamento antigo (sem limitador).

Por que depois do loudnorm e não antes: o `linear=true` aplica ganho fixo (+7 dB no reel-bf-b), então um limitador
antes é desfeito pelo ganho. E o AAC sobe o pico ~1 dB, por isso a margem de 1,2 dB.

Testado no smoke test: render a -22,1 LUFS → -14,0 LUFS. reel-bf-b (26/11): -14,1 LUFS, TP -1,2 a -1,7 dBTP.

## Limites
Medir não é ouvir. O QA sempre lista "escuta humana do mix" (fone e alto-falante de celular) como pendência.
