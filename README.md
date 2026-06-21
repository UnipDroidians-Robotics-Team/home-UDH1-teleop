# home-UDH1-teleop

> [!IMPORTANT]
> Antes de clonar ou utilizar este repositório, leia obrigatoriamente o repositório [`home-UDH1-guide`](https://github.com/UnipDroidians-Robotics-Team/home-UDH1-guide.git).
>
> O guia contém a estrutura correta do workspace, a configuração do ambiente, as dependências e as instruções necessárias para trabalhar com a plataforma UDH1.
>
> **Não clone este repositório antes de concluir as instruções apresentadas no guia.**

## Descrição

Este repositório contém o pacote ROS 2 responsável pela teleoperação por teclado da plataforma robótica UDH1.

O nó publica comandos de velocidade no tópico `cmd_vel` enquanto as teclas de movimento permanecem pressionadas. Ao soltar a última tecla, o robô recebe automaticamente um comando de parada.

Este é um repositório privado destinado ao uso interno da equipe UnipDroidians.

## Estrutura do repositório

```text
home-UDH1-teleop/
├── resource/
│   └── udh1_teleop
├── test/
├── udh1_teleop/
│   ├── __init__.py
│   └── teleop_keyboard.py
├── .gitignore
├── package.xml
├── setup.cfg
├── setup.py
└── README.md
```

O nome interno do pacote ROS 2 permanece:

```text
udh1_teleop
```

## Funcionamento

O executável `teleop_keyboard`:

- publica mensagens `geometry_msgs/Twist` no tópico `cmd_vel`;
- publica continuamente a `20 Hz` enquanto houver teclas pressionadas;
- interrompe o movimento ao soltar a última tecla;
- permite parada imediata pela tecla `K`;
- encerra a execução pela tecla `Esc`.

## Controles

| Tecla                | Comando               |
| -------------------- | --------------------- |
| `W` ou `I`           | Avançar               |
| `S` ou `,`           | Recuar                |
| `A` ou `J`           | Girar para a esquerda |
| `D` ou `L`           | Girar para a direita  |
| `U`, `O`, `M` ou `.` | Movimentos combinados |
| `K`                  | Parada imediata       |
| `Esc`                | Encerrar o nó         |

## Parâmetros

| Parâmetro | Valor padrão | Descrição                                  |
| --------- | -----------: | ------------------------------------------ |
| `speed`   |        `0.5` | Velocidade linear em metros por segundo    |
| `turn`    |        `1.0` | Velocidade angular em radianos por segundo |

## Requisitos

O ambiente deve estar preparado conforme o `home-UDH1-guide`.

Principais dependências:

- Ubuntu 22.04;
- ROS 2 Humble;
- Python 3.10;
- `rclpy`;
- `geometry_msgs`;
- `rcl_interfaces`;
- biblioteca Python `pynput`;
- pacote `home-UDH1-bringup`.

## Clonagem

> [!WARNING]
> Antes de executar o clone, confirme que todas as instruções do `home-UDH1-guide` foram concluídas.

```bash
cd ~/UnipDroidian/Home/UDH1/src
git clone https://github.com/UnipDroidians-Robotics-Team/home-UDH1-teleop.git
```

## Compilação

Na raiz do workspace:

```bash
cd ~/UnipDroidian/Home/UDH1
colcon build --packages-select udh1_teleop --symlink-install
source install/setup.bash
```

## Execução

Primeiro, inicialize os componentes necessários pelo pacote de bringup:

```bash
ros2 launch udh1_bringup udh1_teleop.launch.py
```

Em outro terminal, carregue o workspace:

```bash
cd ~/UnipDroidian/Home/UDH1
source install/setup.bash
```

Execute a teleoperação:

```bash
ros2 run udh1_teleop teleop_keyboard
```

Também é possível alterar as velocidades ao iniciar o nó:

```bash
ros2 run udh1_teleop teleop_keyboard --ros-args -p speed:=0.4 -p turn:=0.8
```

## Observações

- Execute o nó em um terminal que esteja com foco para receber os comandos do teclado.
- Antes dos primeiros testes, mantenha as rodas suspensas.
- Utilize a tecla `K` para parada imediata.
- O tópico publicado atualmente é `cmd_vel`.

## Contribuição

As alterações devem seguir o fluxo de branches, commits e Pull Requests definido no `CONTRIBUTING.md` da organização.

Não faça alterações diretamente na branch `main`.

## Repositórios relacionados

- [`home-UDH1-guide`](https://github.com/UnipDroidians-Robotics-Team/home-UDH1-guide.git)
- [`home-UDH1-bringup`](https://github.com/UnipDroidians-Robotics-Team/home-UDH1-bringup.git)
- [`home-UDH1-firmware`](https://github.com/UnipDroidians-Robotics-Team/home-UDH1-firmware.git)
- [`home-UDH1-navigation`](https://github.com/UnipDroidians-Robotics-Team/home-UDH1-navigation.git)
- [`home-UDH1-description`]()
- [`home-UDH1-interaction`]()
