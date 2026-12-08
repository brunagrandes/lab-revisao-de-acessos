# Laboratório: Revisão de Acessos

**Laboratório de GRC · Série Construtora Alicerce · Gestão de identidades e acessos**

Cruzamento entre a lista do RH e as contas de três sistemas para achar acessos que não deveriam existir: contas de desligados, privilégios em excesso, contas compartilhadas e conflitos de segregação de funções.

> A Construtora Alicerce é uma empresa fictícia. Nomes, contas e datas foram criados para este laboratório.

📽️ **Apresentação:** [lab-revisao-de-acessos.pdf](lab-revisao-de-acessos.pdf)

---

## Estrutura do repositório

```
lab-revisao-de-acessos/
├── dados/
│   ├── rh.csv                  # 17 pessoas: cargo, setor, situação e data de desligamento
│   ├── usuarios.csv            # 39 acessos em ERP, nuvem de projetos e e-mail
│   └── perfis_permitidos.csv   # matriz: que perfis cada setor pode ter em cada sistema
├── analise_acessos.py          # aplica as 7 regras e gera achados.csv
├── achados.csv                 # resultado da revisão
└── lab-revisao-de-acessos.pdf  # apresentação
```

**Como rodar:** `python analise_acessos.py` (Python 3, sem bibliotecas extras).

## O cenário

| | |
|---|---|
| **A empresa** | Construtora fictícia com sede e canteiros de obra. A amostra revisada tem 17 pessoas: 14 ativas e 3 desligadas nos últimos meses. |
| **Os sistemas** | ERP financeiro, nuvem de projetos e e-mail corporativo. Além dos funcionários, há contas de terceiros e contas compartilhadas. |
| **A revisão** | Feita em 30/11/2026, cruzando 39 acessos com a lista do RH e com a matriz de perfis que cada setor pode ter. |

## Método: sete regras

| Regra | O que procura | Severidade |
|---|---|---|
| 1. Conta de desligado | Pessoa que saiu da empresa com conta ativa, ou com login depois da saída | Alta a crítica |
| 2. Conta compartilhada | Conta genérica usada por várias pessoas | Alta |
| 3. Privilégio incompatível | Perfil fora da matriz permitida para o setor | Alta |
| 4. Privilegiado sem MFA | Administrador ou aprovador sem autenticação multifator | Alta |
| 5. Segregação de funções | Mesma pessoa cadastra fornecedor e aprova pagamento | Alta |
| 6. Conta sem uso | Mais de 90 dias sem login | Média |
| 7. Terceiro sem prazo | Conta de fornecedor sem data de término | Média |

## Resultado geral

**Mais de um terço dos acessos tinha algum problema.**

| 39 | 16 | 12 | 1 |
|:-:|:-:|:-:|:-:|
| acessos revisados em três sistemas | achados, entre eles 11 de severidade alta | contas diferentes com pelo menos um problema | caso crítico: login depois do desligamento |

Distribuição: 1 achado crítico, 11 altos e 4 médios. Ao todo, 15 dos 39 acessos (38%) caíram em pelo menos uma regra.

## Achados por regra

| Regra | Contas | Qtd | Severidade |
|---|---|:-:|---|
| Login após o desligamento | roberto.dias (nuvem) | 1 | 🟣 Crítica |
| Conta ativa de desligado | larissa.pinto, eduardo.freitas (e-mail, nuvem, ERP) | 4 | 🔴 Alta |
| Conta compartilhada | obra01 (nuvem), estagiario (e-mail) | 2 | 🔴 Alta |
| Privilégio incompatível | fernanda.lima (aprova pagamentos), lucas.ferreira (admin da nuvem) | 2 | 🔴 Alta |
| Privilegiado sem MFA | ana.ribeiro, suporte.erp (ERP) | 2 | 🔴 Alta |
| Segregação de funções | carlos.mendes (cadastra e aprova no ERP) | 1 | 🔴 Alta |
| Conta sem uso | fernanda.lima (ERP), tatiane.gomes (nuvem) | 2 | 🟡 Média |
| Terceiro sem prazo | suporte.erp, consultoria.bim | 2 | 🟡 Média |

A lista completa, linha a linha, está em [`achados.csv`](achados.csv).

## O achado crítico

**Roberto saiu em agosto. A conta dele entrou na nuvem em outubro.**

Desligado em 15/08, a conta de Roberto Dias fez login na nuvem de projetos em 02/10, 48 dias depois. Isso deixa de ser só um achado de auditoria: vira um incidente, que segue para o plano de resposta com preservação dos registros.

## Tratamento

| Achado | Ação | Controle ISO 27001 | Prazo |
|---|---|---|---|
| Login após desligamento | Bloquear a conta, preservar os registros e abrir incidente | A.5.24, A.6.5 | Imediato |
| Contas de desligados | Desativar e passar os arquivos ao gestor | A.5.18, A.6.5 | 24 horas |
| Privilégio incompatível | Rebaixar para o perfil da matriz | A.5.15, A.8.2 | 7 dias |
| Privilegiado sem MFA | Ativar MFA em todos os perfis sensíveis | A.8.5 | 7 dias |
| Contas compartilhadas | Trocar por contas nominais | A.5.16 | 30 dias |
| Segregação de funções | Separar cadastro e aprovação entre duas pessoas | A.5.3 | 30 dias |
| Conta sem uso | Desativar após confirmação do gestor | A.5.18 | 30 dias |
| Terceiro sem prazo | Definir data de término no contrato e no sistema | A.5.19, A.5.20 | 30 dias |

## Processo contínuo: o ciclo de vida do acesso

| Etapa | O que acontece |
|---|---|
| **Entrada** | O RH avisa a TI na contratação, e o perfil sai da matriz do setor |
| **Mudança** | Troca de cargo ou setor revisa os perfis antigos |
| **Saída** | Contas bloqueadas em até 1 dia útil após o desligamento |
| **Revisão** | A cada trimestre, o dono de cada sistema confirma quem deve continuar |
| **Registro** | A evidência da revisão fica guardada para auditoria |

**Indicadores:** 100% das contas de desligados bloqueadas em 1 dia útil · nenhuma conta compartilhada · 100% dos perfis privilegiados com MFA.

## O que aprendi

1. **O RH é uma fonte de segurança.** Sem a lista de desligados, nenhum sistema sabe quem não deveria mais entrar.
2. **Achado pode virar incidente.** Uma conta esquecida é risco. Uma conta esquecida que foi usada é incidente.
3. **Matriz de perfis evita discussão.** Com a regra escrita, o rebaixamento de um privilégio é processo, não opinião.
4. **Automatizar ajuda a repetir.** Um script simples transforma a revisão trimestral numa tarefa de minutos.

## Referências

- ISO/IEC 27001:2022, Anexo A: controles A.5.3, A.5.15, A.5.16, A.5.18, A.5.19, A.5.20, A.5.24, A.6.5, A.8.2 e A.8.5
- NIST Cybersecurity Framework 2.0: categoria PR.AA (gestão de identidade, autenticação e controle de acesso)

---

**Autora:** Bruna Grandes Rodrigues · Arquiteta e urbanista · Cisco CCST Cybersecurity
📧 brunagrandesr@gmail.com · Dezembro de 2026
