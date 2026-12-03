# Rodar na nuvem (Claude Code na web, sem o Mac)

Testado em 03/12/2026 num container Linux do Claude Code na web (Python 3.13, ffmpeg, Node 22, Chromium do
Playwright): a lib `estudio_ds`, o `teste_fumaca.py`, `hyperframes lint` e `hyperframes snapshot` rodaram com
`npx -y hyperframes` (v0.10.10). O render segue o mesmo caminho do snapshot.

## O que muda em relação ao Mac
| Coisa | Mac | Nuvem |
|---|---|---|
| CLI do HyperFrames | a embutida no app Studio | `npx -y hyperframes` (ou `editor.cli` no projeto.json). Se o Chrome não for achado: `PUPPETEER_EXECUTABLE_PATH=/opt/pw-browsers/chromium` |
| Revisão do corte (decisão 2) | `hyperframes open .` no app | entregue `renders/draft.mp4` + `midia.contact_sheet`; o aprovador assiste no celular |
| Transcrição | faster-whisper no MPS (~27 s por 4,5 min) | `uv run --no-project --with faster-whisper ...` na CPU (mais lento; a 1ª vez baixa o modelo, então rode sem `HF_HUB_OFFLINE=1`) |
| Biblioteca de som | volume de rede (`som.biblioteca`) | não existe: deixe `som.biblioteca` como está e passe caminhos de SFX guardados no repositório direto ao `sons.preparar(...)`; sem SFX, o draft sai sem som com aviso |
| Fontes | `.estudio-video/fontes/` | as mesmas, se estiverem versionadas no repositório (sem elas a página cai na fonte do sistema) |
| Brutos | pasta local / iCloud | precisam estar no repositório, num anexo ou baixados na sessão |

## Instalar o plugin numa sessão na nuvem
1. O repositório do projeto (ex.: `intervenha`) e o `maurotagliatte/skills` precisam estar no ambiente da sessão.
2. No repositório do projeto, `.claude/settings.json`:
   ```json
   {
     "extraKnownMarketplaces": {
       "mauro-skills": {"source": {"source": "github", "repo": "maurotagliatte/skills"}}
     },
     "enabledPlugins": {"estudio-video@mauro-skills": true}
   }
   ```
   A sessão carrega o marketplace e liga o plugin sozinha. Se o GitHub privado não for acessível para o marketplace,
   use o clone local: `/plugin marketplace add <pasta do clone de skills>` e `/plugin install estudio-video@mauro-skills`.
3. `.estudio-video/` versionado na raiz do repositório do projeto (copie de `exemplos/<cliente>/` ou de `modelo-projeto/`).
4. Rode os scripts da raiz do repositório do projeto (a lib acha o `.estudio-video/` subindo a partir da pasta atual).
