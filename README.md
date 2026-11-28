<p align="center">
  <img src="assets/banner.png" alt="ACNL-Recomp" width="760">
  <br>
  <a href="https://github.com/Lucas4411/ACNL-Recomp/releases"><img src="https://img.shields.io/badge/vers%C3%A3o-v3.0.2-00B894?style=flat-square" alt="Versão 3.0"></a>
  <a href="https://opencode.ai"><img src="https://img.shields.io/badge/built%20with-OpenCode-00B894?style=flat-square" alt="Built with OpenCode"></a>
</p>

# ACNL-Recomp

Launcher, instalador e versão portátil do **ACNL-Recomp**, a recompilação
estática de *Animal Crossing: New Leaf* (Nintendo 3DS) para x86_64.

A versão **3.0** substitui o antigo launcher PowerShell/WPF por uma interface
em **PySide6/Qt**, com nova identidade visual, saudações dinâmicas, animações e
**Rich Presence no Discord** — mantendo compatibilidade com o
`launcher_config.json` e o `settings.toml` das versões anteriores. Hoje o jogo
roda no Windows; a interface, configs e estatísticas também funcionam em outros
sistemas.

O projeto **não contém ROM, assets, saves nem código do jogo**. Você precisa de
uma cópia legítima e gerar o seu próprio dump (`.3ds` ou `.cxi`).

> **Usuário final:** baixe o instalador ou a versão portátil na página de
> [Releases](https://github.com/Lucas4411/ACNL-Recomp/releases) — não é preciso
> compilar nada.

> **Linux:** ainda não existe uma versão pronta, mas **planejo fazer uma no
> futuro**. O launcher em PySide6/Qt já é multiplataforma; o que falta é o
> runtime do jogo (Zakuro e 3dsrecomp são binários Windows x86_64) e um
> bootstrap fora do PowerShell. Por enquanto, rodar o código no Linux abre a
> interface e mexe com configs/estatísticas, mas o jogo não inicia.

---

## Downloads

| Arquivo | Para que serve |
| :--- | :--- |
| `ACNL-Setup-3.0.2.exe` | Instalador: copia tudo para `%LOCALAPPDATA%\ACNL-Recomp` |
| `ACNL-Portable-3.0.2.zip` | Portátil: pasta independente, sem instalação |
| `ACNL-Installer-v3.0.2.zip` | Instalador + documentação |
| `3dsrecomp.exe` | Recompilador (usado pelo bootstrap se faltar) |
| `SHA256SUMS.txt` | Hashes para conferir o download |

Todos os arquivos estão em
[Releases](https://github.com/Lucas4411/ACNL-Recomp/releases/tag/v3.0.2). O
instalador e a portátil já incluem o **`3dsrecomp.exe`** e baixam o **Zakuro** e
o **w64devkit (GCC)** no primeiro uso, sempre com verificação por SHA256. Se o
`3dsrecomp` faltar, o bootstrap baixa automaticamente da release do projeto.

---

## Novidades da v3.0.2

- **Correção do bootstrap:** o `3dsrecomp` agora é **baixado automaticamente**
  quando falta, passa a vir dentro do setup/portátil e **não bloqueia mais** a
  abertura do launcher se o download falhar.
- Launcher reescrito em **PySide6/Qt**, com tema "folha modernizada".
- **5 abas:** Jogar, Gráficos, Controles, Estatísticas e Sobre.
- **Saudações automáticas** com usuário do PC e período do dia, sem repetir a anterior.
- **Discord Rich Presence** enquanto o jogo roda: nome, ROM e tempo de sessão.
- **Novo ícone** multi-resolução (16–256 px) e ícone correto na barra de tarefas.
- **Compatibilidade** com `launcher_config.json` e `settings.toml` preservada.
- **Portátil** com `portable.flag`, mantendo o config dentro da própria pasta.

> As releases **v3.0.1**, **v3.0** e **v2.0** continuam disponíveis em
> [`releases/tag/v3.0.1`](https://github.com/Lucas4411/ACNL-Recomp/releases/tag/v3.0.1),
> [`releases/tag/v3.0`](https://github.com/Lucas4411/ACNL-Recomp/releases/tag/v3.0)
> e [`releases/tag/v2.0`](https://github.com/Lucas4411/ACNL-Recomp/releases/tag/v2.0).

---

## O que tem neste repositório

| Pasta | Conteúdo |
| :--- | :--- |
| `launcher_py/` | Launcher em PySide6 (código, assets, `build.spec`, testes e README) |
| `launcher/` | Launcher antigo em PowerShell/WPF — **legado**, não é mais distribuído |
| `installer/` | `ACNL-Bootstrap.ps1`, `installer.iss` e o ícone do instalador |
| `build/` | Scripts que geram o launcher, o setup e o zip portátil |
| `portable/` | `INICIAR.cmd` e `ATUALIZAR-DEPENDENCIAS.cmd` |
| `docs/` | `LEIA-ME.txt`, `COMO-COMPILAR.md` e `PUBLICAR.md` |
| `assets/` | Logo, banner e ícone multi-resolução (SVG, PNG e `.ico`) |

---

## Como o projeto funciona

1. O **instalador** (Inno Setup) copia `ACNL-Launcher.exe` (PyInstaller, com Qt
   embutido), `ACNL-Bootstrap.exe`, o config padrão e a documentação.
2. Ao final da instalação, o **bootstrap** baixa o Zakuro e o w64devkit da página
   oficial de releases, com até 3 tentativas, progresso e ETA, sempre validando
   SHA256.
3. O **launcher** configura o Zakuro, lê/escreve `settings.toml`, mostra
   estatísticas e controles, usa o `3dsrecomp` **quando ele está presente** e
   inicia o jogo.
4. Enquanto o jogo roda, o **Discord Rich Presence** mostra o nome do usuário,
   a ROM e o tempo de sessão.

O `settings.toml` fica em `%APPDATA%\zakuro` nos dois modos. O config do launcher
fica ao lado do executável; na versão portátil isso é garantido pelo
`portable.flag`.

---

## Recursos do launcher

- **Jogar:** seleção de ROM, recompilação com progresso e cancelamento, JOGAR,
  abrir saves, backup ZIP, log e `settings.toml`.
- **Gráficos:** API gráfica, rasterizador, resolução interna 1x–6x, tamanho da
  janela, disposição das telas, filtro, escala inteira, 3D, texturas HD e
  interpolação de frames.
- **Preencher tela (16:9):** usa apenas a tela superior em widescreen, sem
  bordas pretas. No jogo, `F10` alterna para a tela inferior.
- **Controles:** remapeamento completo de teclado e controle.
- **Estatísticas:** tempo total, sessões, última sessão e histórico recente.
- **Sobre:** créditos, links e aviso legal.
- **Saudações:** prefixo do horário + usuário do PC + complemento sorteado ao
  abrir, ganhar foco ou clicar na frase — sem repetir o anterior.
- **Discord:** presença ativa somente durante a sessão — mostra `Jogando como
  <usuário>`, a ROM e o tempo decorrido, e some ao fechar o jogo ou o launcher.

A interface é multiplataforma, mas **ainda não há build para Linux** — veja o
aviso no início deste README. Zakuro e 3dsrecomp são binários Windows x86_64 e
o bootstrap continua em PowerShell; fora do Windows, UI, configs e estatísticas
funcionam, mas o jogo não inicia.

---

## Rodando do código

Requer **Python 3.10+**. Para jogar, ainda é necessário estar no Windows e ter
Zakuro, DLL recompilada e ROM.

```powershell
python -m pip install -r launcher_py\requirements.txt
python launcher_py\src\main.py
```

---

## Gerando os executáveis

Passo a passo completo em [`docs/COMO-COMPILAR.md`](docs/COMO-COMPILAR.md).

```powershell
# 1. dependências (uma vez)
python -m pip install -r launcher_py\requirements.txt
Install-Module ps2exe -Scope CurrentUser

# 2. (opcional) coloque 3dsrecomp.exe em installer\
# 3. gera launcher + bootstrap
powershell -ExecutionPolicy Bypass -File build\build-launcher.ps1

# 4. gera o instalador
powershell -ExecutionPolicy Bypass -File build\build-installer.ps1

# 5. gera a versão portátil
powershell -ExecutionPolicy Bypass -File build\build-portable.ps1
```

Saídas: `installer\output\ACNL-Setup-3.0.2.exe` e `dist\ACNL-Portable-3.0.2.zip`.

---

## Discord Rich Presence

O Application ID e a chave do asset ficam em
`launcher_py/src/discord_presence.py`. A imagem exibida no Discord precisa ser
enviada em **Rich Presence → Art Assets** do app no
[Developer Portal](https://discord.com/developers/applications) com o nome
`acnl_recomp`; o PNG pronto está em `assets/acnl-recomp-512.png`.

Se o Discord estiver fechado, o launcher segue funcionando normalmente.

---

## Identidade visual

A logo e o ícone ficam em [`assets/`](assets):

| Arquivo | Uso |
| :--- | :--- |
| `logo.svg` / `banner.png` | Banner horizontal para o README e divulgação |
| `logo-claro.svg` / `logo-escuro.svg` | Versões sem fundo |
| `icone.svg` / `icone.png` | Ícone quadrado (512×512) |
| `icone-transparente.svg` | Ícone sem fundo |
| `acnl-recomp.ico` | Ícone multi-resolução (16–256) para Windows |
| `acnl-recomp-512.png` | PNG para upload no Discord Developer Portal |

Paleta: verde `#00B894` / `#3DDC84` sobre fundo escuro `#0E1A16`.

---

## Aviso legal

Este projeto **não contém e não distribui ROM, assets ou qualquer material
protegido por direitos autorais da Nintendo**. É necessário possuir uma cópia
legítima do jogo e gerar o seu próprio dump.

*Animal Crossing* e *Nintendo 3DS* são marcas registradas da Nintendo Co., Ltd.
Projeto sem fins lucrativos, para uso pessoal e preservação.

Zakuro e 3dsrecomp são distribuídos sob a licença MIT. O w64devkit (GCC) tem
licenças próprias. Veja [`THIRD-PARTY-NOTICES.txt`](THIRD-PARTY-NOTICES.txt).

---

## Créditos

- **Lucas4411** — autor do projeto e do launcher — <https://github.com/Lucas4411>
- **OpenCode** — agente de IA usado no desenvolvimento — <https://opencode.ai>
- [3dsrecomp](https://github.com/fearkov/3dsrecomp) — recompilador estático de
  binários ARM11 do Nintendo 3DS.
- [Zakuro](https://github.com/fearkov/zakuro) — runtime e emulador HLE em Rust.
- [w64devkit](https://github.com/skeeto/w64devkit) — kit portátil com GCC.
- [PySide6](https://doc.qt.io/qtforpython/) — interface do launcher.
- [pypresence](https://github.com/qwertyquerty/pypresence) — Rich Presence.
- [Inno Setup](https://jrsoftware.org/isinfo.php) — gera o instalador.
- [ps2exe](https://github.com/MScholtes/PS2EXE) — compila o bootstrap PowerShell
  em `.exe`.

Lista completa de pessoas e projetos em [`CONTRIBUTORS.md`](CONTRIBUTORS.md).
