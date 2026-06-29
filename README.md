# Dijkstra Race

Jogo local/offline para apresentação do algoritmo de Dijkstra. O apresentador controla as rodadas e os jogadores acessam pelo navegador, escolhendo diretamente no grafo o próximo nó a ser percorrido.

O projeto foi pensado para uso em sala de aula, laboratório ou seminário, funcionando em rede local por cabo ou Wi-Fi.

## Funcionalidades

- 100% local/offline, sem Supabase, Vercel ou banco externo.
- Servidor em Python com Flask.
- Tela do apresentador em `/host`.
- Tela dos jogadores em `/`.
- Tutorial + 3 fases com dificuldade progressiva.
- Seleção direta dos nós no grafo.
- Custos exibidos dinamicamente apenas nos caminhos disponíveis da etapa.
- Destaque visual para caminho percorrido, opções disponíveis e caminho final.
- Ranking com avatares.
- Pontuação com bônus por velocidade.
- Gráfico de respostas da rodada para o apresentador.

## Requisitos

Apenas o computador do apresentador precisa instalar os requisitos abaixo:

- Python 3.10 ou superior
- Flask

Os jogadores não precisam instalar nada. Eles acessam pelo navegador.

## Instalação

Clone o repositório ou baixe o projeto e abra a pasta no terminal.

```bash
pip install -r requirements.txt
```

## Como rodar

No computador do apresentador, execute:

```bash
python app.py
```

O terminal mostrará os endereços disponíveis.

Tela do apresentador:

```text
http://localhost:5000/host
```

Tela dos jogadores:

```text
http://IP-DO-COMPUTADOR:5000/
```

Exemplo:

```text
http://192.168.0.20:5000/
```

## Como usar em sala

1. Conecte o computador do apresentador e os computadores/celulares dos jogadores na mesma rede local.
2. No computador do apresentador, rode `python app.py`.
3. Abra `http://localhost:5000/host` no navegador e projete essa tela.
4. Informe aos jogadores o código da sala e o endereço de acesso.
5. Cada jogador entra, informa o nome e escolhe um avatar.
6. O apresentador inicia o tutorial e avança as etapas.

## Rede local

O jogo não precisa de internet, mas precisa que os dispositivos estejam na mesma rede.

Funciona com:

- rede cabeada de laboratório;
- Wi-Fi local;
- roteador sem internet;
- hotspot, desde que permita comunicação entre dispositivos.

Se os jogadores não conseguirem acessar, verifique:

- se todos estão na mesma rede;
- se o IP usado é o IPv4 correto do computador do apresentador;
- se o firewall do Windows permitiu o acesso ao Python;
- se a porta `5000` não está bloqueada.

## Estrutura do projeto

```text
dijkstra-race/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── static/
│   ├── style.css
│   ├── app-icon.png
│   ├── favicon.png
│   └── avatars/
└── templates/
    ├── host.html
    └── index.html
```

## Publicação no GitHub

Para subir como repositório público:

```bash
git init
git add .
git commit -m "Versao inicial do Dijkstra Race"
git branch -M main
git remote add origin https://github.com/SEU-USUARIO/dijkstra-race.git
git push -u origin main
```

Não há chaves privadas, banco externo ou arquivos `.env` obrigatórios neste projeto.

## Observação

Este projeto foi feito para uso educacional em seminários e aulas sobre o algoritmo de Dijkstra.


## Correção de pareamento de jogadores

- O jogador sempre deve entrar pela tela inicial, informando nome e escolhendo um perfil/avatar.
- O código da sala é opcional no modo local; caso seja informado, precisa ser igual ao código exibido pelo apresentador.
- Ao clicar em **Reiniciar sala**, todos os jogadores antigos são invalidados e voltam automaticamente para a tela de entrada.
- Se aparecer “jogador não encontrado”, limpe o cache/localStorage ou use esta versão corrigida, que já faz essa limpeza automaticamente.
