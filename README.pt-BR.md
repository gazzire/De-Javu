# De-Javu

[![Read in English](https://img.shields.io/badge/Read%20in-English-2ea44f)](README.md)

Um bilhete automático para a próxima conversa do Claude Code: quando uma termina, ele anota onde você parou; a próxima na mesma pasta já lê.

Python 3.10 ou mais novo, sem instalar mais nada. Tudo fica no seu computador.

## O que guarda

Os últimos cinco pedidos, a última resposta e os arquivos mudados pelas ferramentas de edição. Chaves e senhas que ele reconhece ficam escondidas. Arquivo mudado por comando de terminal não entra nessa lista, mas num projeto com git o bilhete leva também o ramo, os últimos commits e o que não foi salvo.

A próxima conversa na mesma pasta recebe o bilhete por 14 dias, marcado como registro e não como ordem. Conversa retomada não recebe.

## Ligar

```
python install.py
python install.py --remove
```

## Ler o bilhete

```
python show.py C:\caminho\do\projeto
```

## Continuar em outra IA

Acabou o limite do Claude? Passe o trabalho para o Codex, Gemini ou Cursor:

```
python pass.py C:\caminho\do\projeto --file
```

Depois diga à outra IA: leia DEJAVU.md. O arquivo tem os últimos pedidos, a resposta e os arquivos mudados, com as chaves reconhecidas escondidas, e fica fora do git. Sem `--file` o bilhete só aparece na tela. A empresa da outra IA recebe o que ela ler, então olhe o arquivo antes.

## Testes

```
python -m unittest discover -s tests -t .
```

[MIT](LICENSE)
