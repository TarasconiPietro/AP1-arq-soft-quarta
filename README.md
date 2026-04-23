# 🎮 Antigravity Price Tracker

Um sistema de rastreamento e comparação de preços para Consoles e Hardware Gamers. Construído sob os princípios de **Arquitetura Hexagonal (Ports & Adapters)** e **CQRS**, o sistema capta históricos de preços do Amazon e plota a inflação das ofertas ao longo do tempo de forma automática e performática.

## 🚀 Como Executar Localmente

O projeto requer apenas **Python 3**. Não há necessidade de bibliotecas externas complexas.

### 1. Alimentar a Base de Dados (Diariamente)
Execute o robô principal para ler os registros do Web Crawler atualizados, aplicar as regras de negócio de classificação e salvar o estado (snapshot) no Banco de Dados Histórico SQLite:

```bash
python main.py
```
> Rode este comando periodicamente para alimentar o histórico de preços temporal e gerar os gráficos de tendências mais precisos.

### 2. Acessar o Painel Analytics Gráfico (Dashboard Web)
Para visualizar o histórico interativo e gerenciar o envio aos melhores links das ofertas, utilize a interface Web em tempo real.

```bash
python presentation/web_dashboard/app.py
```
> O servidor iniciará. Abra no seu navegador: **http://localhost:8080** para vizualizar os painéis corporativos.

---
*(Opcional) Interface via Linha de Comando (CLI Dashboard)*
O projeto também conta com a versão de terminal ASCII, que pode ser ativada por:
`python presentation/cli_dashboard.py`
# AP1-arq-soft-quarta
# AP1-arq-soft-quarta
