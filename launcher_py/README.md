# ACNL-Recomp Launcher (PySide6)

Substituto do `launcher/ACNL-Launcher.ps1`. Mantém o bootstrap em PowerShell e
é compatível com o `launcher_config.json` e o `settings.toml` atuais.

## Estrutura

```
src/
  main.py          ponto de entrada
  paths.py         raiz do projeto, modos setup/portátil, descoberta de ROM
  config.py        launcher_config.json (compatível com a versão antiga)
  toml_config.py   %APPDATA%\zakuro\settings.toml
  greetings.py     saudações por período + nome do usuário do PC
  discord_presence.py  Rich Presence enquanto o jogo está rodando
  processes.py     Zakuro, 3dsrecomp, backup, abertura de pastas
  theme.py         QSS da identidade "folha modernizada"
  anim.py          fade, pulse e ripple dos botões
  ui.py            janela com 5 abas
assets/            ícone e SVG usados pela janela e pelo PyInstaller
build.spec         receita do PyInstaller (exe único)
```

## Rodando do código-fonte

```powershell
python -m pip install -r requirements.txt
python src\main.py
```

## Gerando os executáveis

```powershell
python -m pip install -r requirements.txt
Install-Module ps2exe -Scope CurrentUser

.\build\build-launcher.ps1        # installer\ACNL-Launcher.exe + ACNL-Bootstrap.exe
.\build\build-installer.ps1       # installer\output\ACNL-Setup-3.0.2.exe
.\build\build-portable.ps1        # dist\ACNL-Portable-3.0.2.zip
```

O `ACNL-Launcher.exe` é **onefile**: Qt e assets ficam embutidos, sem DLLs
soltas. O `ACNL-Bootstrap.exe` continua sendo gerado do PowerShell original.

## Setup vs portátil

| | Setup | Portátil |
|---|---|---|
| Instalação | `%LOCALAPPDATA%\ACNL-Recomp` | ao lado de `INICIAR.cmd` |
| Config | `%LOCALAPPDATA%\ACNL-Recomp\launcher_config.json` | pasta portátil |
| `settings.toml` | `%APPDATA%\zakuro\settings.toml` | idem (fora da pasta) |
| Marcação | nenhuma | `portable.flag` na raiz |
| Dependências | `ACNL-Bootstrap.exe -Auto` | `INICIAR.cmd` / `ATUALIZAR-DEPENDENCIAS.cmd` |

A janela mostra o modo no rodapé da sidebar.

## Saudações

`prefixo, nome do usuário do PC, complemento aleatório`, com 6 frases por
período (madrugada/manhã/tarde/noite) e extras em 06/12/18/23h. O nome e a hora
são detectados automaticamente; não há controles para alterá-los. A frase é
sorteada ao abrir, ao ganhar foco e a cada clique na saudação, nunca repetindo
o complemento anterior.

## Discord (Rich Presence)

Enquanto o jogo está rodando, o Discord mostra `Jogando como <usuário do PC>`,
`Animal Crossing: New Leaf · <ROM>` e o tempo de sessão. A presença é limpa ao
fechar o jogo ou o launcher, e falhas de conexão são ignoradas silenciosamente.

O Application ID fica em `src/discord_presence.py` (`CLIENT_ID`). A imagem
exibida vem do asset `acnl_recomp` enviado em **Rich Presence → Art Assets** do
app no Discord Developer Portal — o `.ico` local não é usado pelo Discord.

## Compatibilidade

- `settings.toml` tem prioridade sobre o JSON para gráficos/controles.
- `New3DS` vira `--new3ds`; `Mute` vira `--mute` e também vai para o TOML.
- `--recompiled` recebe a pasta `output`, não o nome da DLL.
- A recompilação limpa `*.o`, lê os logs em `%TEMP%` e mata a árvore de
  processos no cancelamento (`taskkill /T /F` no Windows).
- Zakuro e 3dsrecomp continuam binários Windows x86_64; fora do Windows a UI,
  os configs e as estatísticas funcionam, mas o jogo não inicia.
