# Text schwärzen Plus

[English](README.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Italiano](README.it.md) · Português · [日本語](README.ja.md) · [中文](README.zh.md)

Tarja o **texto** em imagens, PDFs e arquivos de texto — no Windows, Linux, macOS e Android.
Tudo acontece no aparelho: sem rede, sem conta, nada é enviado.
O nome diz o que faz: o que é tarjado é o *texto* na imagem, não a imagem.

![Text schwärzen Plus](notizen/bilder/social-preview-1280x640.png)

## Baixar

| Sistema | Arquivo |
|---|---|
| Windows | `Text-schwaerzen-Plus-windows-setup.exe` (instalador: menu Iniciar, atalho, desinstalação) ou `.zip` sem instalação |
| macOS | `.pkg` (instala «Text schwärzen Plus.app»), `.dmg` ou `-macos-rechner.zip` |
| Linux | `.deb`, `.tar.gz` ou `-linux-installer.tar.gz` (usa o Python do sistema) |
| Android | `.apk` — não está na Play Store; o aparelho pede permissão uma vez |

**Todas as versões:** https://github.com/Suilui1/text-schwaerzen-plus/releases/latest — cada arquivo nasce de um único caminho de compilação para os quatro sistemas.

## O que ele sabe fazer

- **Dirigido automaticamente:** endereços, telefones, IBAN, chaves, cabeçalhos, saudações, nomes, códigos e números de cliente
- **Tudo:** cada linha de texto reconhecida
- **Escolha de palavras:** as palavras reconhecidas como lista com caixas; as marcadas são tarjadas — no lugar exato na imagem, página por página no PDF
- **Lotes:** vários arquivos numa passada — uma intensidade para todos, progresso arquivo por arquivo
- **Conferir:** depois de tarjar, «O texto realmente sumiu?» indica se ainda há texto legível
- **Pré-visualização:** antes de tarjar, ver que tipos as regras atingem — números de telefone, números fiscais e identificadores de IVA alemães incluídos
- **Janela inicial:** imagem, PDF e texto em três cartões; «Editados recentemente» abre o arquivo no aplicativo
- **Informações:** dois links — código-fonte no GitHub e julius-k.de
- **Marcar à mão:** retângulo, realce, sublinhado, tachado, linha, seta, elipse, texto, carimbo, desfoque — cor e espessura escolhidas, objetos movíveis e giratórios por uma alça
- **Buscar no PDF:** encontra uma palavra em **todas** as páginas e tarja cada ocorrência
- **Ver e buscar arquivos de texto:** janela própria, ocorrências marcadas e contadas
- **Oito idiomas** na interface (de, en, fr, es, it, pt, ja, zh)

## Por que é seguro com PDF

Pintar retângulos sobre o texto parece bom, mas o texto continua embaixo e pode ser selecionado e copiado. Este aplicativo reescreve cada página como imagem. O resultado não é mais pesquisável — esse é o preço da segurança, e é intencional.

## Limites, ditos abertamente

- Sempre é preciso olhar o resultado: nomes sem endereço ou número não são reconhecidos com segurança.
- A versão Android ainda não tem todas as ferramentas da versão de computador.
- O Android funciona apenas em dispositivos de 64 bits (arm64); dispositivos de 32 bits não são mais aceitos.
- A versão macOS não é assinada nem notarizada (sem conta de desenvolvedor) — clique direito → Abrir na primeira vez.

## Compilar e testar

```
pip install pillow pymupdf pytesseract
# mais Tesseract com o arquivo de idioma alemão (deu.traineddata)
```
Os pacotes Windows e Linux trazem o Tesseract; não há nada a instalar.
Um único caminho de compilação para os quatro sistemas: `.github/workflows/bauen.yml`.

## Como foi testado

Cada verificação se nomeia e falha em voz alta — nenhuma apenas imprime.
- Computador (macOS, Windows 10, Ubuntu 26.04): doze séries verdes — cada botão, cada diálogo, busca em PDF por todas as páginas, visualizador de texto com busca, oito idiomas, rotação a 100/25/8/7 %, conjuntos de cores, resultados idênticos byte a byte e pixel a pixel.
- Android: 14 testes instrumentados (UIAutomator) num Galaxy S10 (Android 16) e num emulador — todos verdes.

## Código e licença

Código: https://github.com/Suilui1/text-schwaerzen-plus · Licença: veja [LICENSE](LICENSE) · Retorno: [issues](https://github.com/Suilui1/text-schwaerzen-plus/issues)
