"""
Laboratório de Revisão de Acessos - Construtora Alicerce (fictícia)

Cruza a lista de acessos dos sistemas (usuarios.csv) com a lista do RH (rh.csv)
e com a matriz de perfis permitidos por setor (perfis_permitidos.csv).
Gera achados.csv com cada problema encontrado.

Como rodar:  python analise_acessos.py
"""
import csv
from datetime import date

DATA_DA_REVISAO = date(2026, 11, 30)
DIAS_SEM_USO = 90
PERFIS_PRIVILEGIADOS = {"Administrador", "Aprovador de pagamentos"}
CONFLITO_SOD = {"Cadastro de fornecedores", "Aprovador de pagamentos"}


def ler(arquivo):
    with open(f"dados/{arquivo}", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def para_data(texto):
    return date.fromisoformat(texto) if texto else None


rh = {p["nome"]: p for p in ler("rh.csv")}
acessos = ler("usuarios.csv")
permitidos = {}
for linha in ler("perfis_permitidos.csv"):
    permitidos[(linha["setor"], linha["sistema"])] = linha["perfis_permitidos"].split(";")

achados = []


def registrar(regra, severidade, a, detalhe):
    achados.append({"regra": regra, "severidade": severidade, "usuario": a["usuario"],
                    "sistema": a["sistema"], "perfil": a["perfil"], "detalhe": detalhe})


for a in acessos:
    pessoa = rh.get(a["nome"])
    ultimo_login = para_data(a["ultimo_login"])

    # 1. Conta ativa de pessoa desligada (e login depois do desligamento)
    if pessoa and pessoa["situacao"] == "Desligado":
        saida = para_data(pessoa["data_desligamento"])
        if ultimo_login and ultimo_login > saida:
            registrar("Login após o desligamento", "Crítica", a,
                      f"Desligado em {saida}, último login em {ultimo_login}")
        else:
            registrar("Conta ativa de desligado", "Alta", a, f"Desligado em {saida}")
        continue

    # 2. Conta genérica ou compartilhada
    if a["tipo_conta"] == "Genérica":
        registrar("Conta compartilhada", "Alta", a, "Não permite saber quem fez cada ação")

    # 3. Terceiro sem data de expiração
    if a["tipo_conta"] == "Terceiro" and not a["expira_em"]:
        registrar("Terceiro sem prazo de acesso", "Média", a, "Acesso sem data de término")

    # 4. Perfil incompatível com o setor
    if pessoa:
        aceitos = permitidos.get((pessoa["setor"], a["sistema"])) or permitidos.get(("*", a["sistema"]), [])
        if a["perfil"] not in aceitos:
            registrar("Privilégio incompatível com o cargo", "Alta", a,
                      f"{pessoa['cargo']} ({pessoa['setor']}) com perfil {a['perfil']}")

    # 5. Perfil privilegiado sem MFA
    if a["perfil"] in PERFIS_PRIVILEGIADOS and a["mfa"] == "Não":
        registrar("Privilegiado sem MFA", "Alta", a, "Perfil sensível sem autenticação multifator")

    # 6. Conta sem uso há mais de 90 dias
    if ultimo_login and (DATA_DA_REVISAO - ultimo_login).days > DIAS_SEM_USO:
        registrar("Conta sem uso", "Média", a,
                  f"{(DATA_DA_REVISAO - ultimo_login).days} dias sem login")

# 7. Conflito de segregação de funções (a mesma pessoa cadastra e aprova pagamento)
perfis_por_usuario = {}
for a in acessos:
    if a["sistema"] == "ERP":
        perfis_por_usuario.setdefault(a["usuario"], set()).add(a["perfil"])
for usuario, perfis in perfis_por_usuario.items():
    if CONFLITO_SOD <= perfis:
        achados.append({"regra": "Conflito de segregação de funções", "severidade": "Alta",
                        "usuario": usuario, "sistema": "ERP", "perfil": " + ".join(sorted(CONFLITO_SOD)),
                        "detalhe": "A mesma pessoa cadastra fornecedor e aprova o pagamento"})

ordem = {"Crítica": 0, "Alta": 1, "Média": 2}
achados.sort(key=lambda x: (ordem[x["severidade"]], x["regra"], x["usuario"]))
with open("achados.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["regra", "severidade", "usuario", "sistema", "perfil", "detalhe"])
    w.writeheader()
    w.writerows(achados)

print(f"{len(acessos)} acessos revisados, {len(achados)} achados:")
for a in achados:
    print(f"  [{a['severidade']}] {a['regra']}: {a['usuario']} ({a['sistema']})")
