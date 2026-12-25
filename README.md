# 🚀 ASTROSTRIKE

Jogo arcade espacial 2D desenvolvido em **Python** e **Pygame**, com progressão em fases, chefão final, power-up e ranking local.

![ASTROSTRIKE](assets/imagens/principal.png)

## ✨ Funcionalidades

- **Menu completo:** jogar, controles, ranking, sistema e confirmação de saída
- **Progressão em fases:** destrua meteoros até alcançar **30 pontos** para liberar a fase final
- **Três tipos de meteoro:** pequeno, médio e grande, cada um com velocidade, resistência e pontuação próprios
- **Power-up de tiro duplo** coletável durante a partida
- **Chefão final** com barra de vida, movimentação lateral e projéteis próprios
- **Ranking Top 5** com nome e tempo de missão, salvo em `ranking.json`
- **HUD em tempo real:** cronômetro, pontuação e vidas
- **Áudio:** trilha de fundo e efeitos de tiro e explosão
- **Loop a 60 FPS** com navegação completa por teclado

## 🎮 Controles

| Tecla | Ação |
| --- | --- |
| `←` `→` ou `A` `D` | Mover a nave |
| `Espaço` | Atirar |
| `↑` `↓` ou `W` `S` | Navegar nos menus |
| `Enter` | Confirmar |
| `Esc` | Voltar / sair |

## 🛠️ Tecnologias

- Python 3.13
- Pygame 2.6.1
- JSON para persistência do ranking
- Programação orientada a objetos, com classes para jogador, inimigos, chefão, projéteis e power-up

## ▶️ Como executar

```bash
git clone [https://github.com/jasonferraz/Astrostrike.git](https://github.com/jasonferraz/Astrostrike.git)
cd Astrostrike
pip install -r requirements.txt
python main.py