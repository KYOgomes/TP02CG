; ---------------------------------------------------------------
; Script do Inno Setup que gera o instalador do TP1 e TP2 para Windows.
;
; Nao precisa abrir este arquivo: o gerar_executavel_windows.bat, nesta mesma
; pasta, roda o PyInstaller (que gera a pasta windows\TP1eTP2ComputacaoGrafica
; com o .exe e todas as bibliotecas) e depois compila este script.
; Os caminhos abaixo sao relativos a esta pasta (executavel).
; ---------------------------------------------------------------

[Setup]
AppName=TP1 e TP2 Computacao Grafica
AppVersion=2.0
AppPublisher=PUC Minas - Computacao Grafica
DefaultDirName={autopf}\TP1eTP2ComputacaoGrafica
DefaultGroupName=TP1 e TP2 Computacao Grafica
DisableProgramGroupPage=yes
OutputDir=instalador
OutputBaseFilename=InstaladorTP1eTP2ComputacaoGrafica
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "brasil"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "desktopicon"; Description: "Criar um atalho na area de trabalho"; \
    GroupDescription: "Atalhos:"
Name: "fontes"; Description: "Instalar tambem o codigo-fonte do trabalho"; \
    GroupDescription: "Componentes opcionais:"

[Files]
; o PyInstaller ja coloca o Python e as bibliotecas do Tk dentro desta pasta,
; entao o programa roda em maquina que nao tem Python instalado
Source: "windows\TP1eTP2ComputacaoGrafica\*"; DestDir: "{app}"; \
    Flags: ignoreversion recursesubdirs createallsubdirs

; codigo-fonte, instalado so se o usuario marcar a opcao
Source: "..\codigo\*.py";          DestDir: "{app}\codigo_fonte\codigo"; Flags: ignoreversion; Tasks: fontes
Source: "..\testes\*.py";          DestDir: "{app}\codigo_fonte\testes"; Flags: ignoreversion; Tasks: fontes
Source: "..\rodar_windows.bat";    DestDir: "{app}\codigo_fonte";        Flags: ignoreversion; Tasks: fontes
Source: "..\rodar_macos.command";  DestDir: "{app}\codigo_fonte";        Flags: ignoreversion; Tasks: fontes

; manual de utilizacao
Source: "..\MANUAL_TP2.pdf"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\TP1 e TP2 Computacao Grafica"; Filename: "{app}\TP1eTP2ComputacaoGrafica.exe"
Name: "{autodesktop}\TP1 e TP2 Computacao Grafica"; Filename: "{app}\TP1eTP2ComputacaoGrafica.exe"; \
    Tasks: desktopicon

[Run]
Filename: "{app}\TP1eTP2ComputacaoGrafica.exe"; Description: "Abrir o programa agora"; \
    Flags: nowait postinstall skipifsilent
