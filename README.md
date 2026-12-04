# Wappo2003_fixMusic
Wappo is not playing music on JL-mod? This should fix it

O script patch_j2me_midi.py automatiza a extração de um arquivo .jar J2ME, a substituição das referências da API proprietária de mídia da Siemens (com.siemens.mp.media) pela API padrão Java ME (javax.microedition.media) na classe alvo, a atualização opcional de MIDP-1.0 para MIDP-2.0 no manifesto e a remontagem do .jar final.  
​Requisitos
​Para executar o script, você precisa de Python 3 instalado no sistema (no Linux, macOS, Windows ou no Termux no Android). Caso o comando javap (parte de um JDK) esteja disponível no PATH, o script também executa uma validação do bytecode alterado após aplicar o patch.  
​Uso básico
​Abra o terminal na pasta onde o script está salvo e informe o caminho do arquivo .jar original:

```bash
python patch_j2me_midi.py "Wappo 1 (2003).jar"
```
