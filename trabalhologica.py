# -*- coding: utf-8 -*-
import sys
import random
from z3 import *
from itertools import combinations

try:
    N = int(input("Digite o tamanho do tabuleiro: "))
except ValueError:
    print("c Erro: O tamanho deve ser um numero inteiro.")
    sys.exit(1)

linhas = N
colunas = N

# Cenários predefinidos com setas já definidas e limites de estrelas por linha/coluna
limites_linhas_atual = []
for _ in range(N):
    limites_linhas_atual.append(random.randint(0, max(1, N // 2)))

limites_colunas_atual = []
for _ in range(N):
    limites_colunas_atual.append(random.randint(0, max(1, N // 2)))

preset_atual = []
direcoes = ["U", "D", "L", "R", "UR", "DR", "DL", "UL"]
for _ in range(N):
    l = random.randint(1, N)
    c = random.randint(1, N)
    d = random.choice(direcoes)
    preset_atual.append((l, c, d))

# Cria matriz com variáveis booleanas no padrão da biblioteca Z3 com padding no índice 0 para permitir acesso do índice 1 ao n [1..n]
def instanciar_matriz(prefixo, lin, col):
    matriz = []

    linha_vazia = []
    for j in range(col + 1):
        linha_vazia.append(None)
    matriz.append(linha_vazia)

    for i in range(1, lin + 1):
        lin_atual = []
        lin_atual.append(None)
        for j in range(1, col + 1):
            nome_var = prefixo + "_" + str(i) + "_" + str(j)
            lin_atual.append(Bool(nome_var))
        matriz.append(lin_atual)

    return matriz

# Declaração das matrizes de variáveis proposicionais para Estrelas (E) e para as 8 direções de Setas
E  = instanciar_matriz("E", linhas, colunas)
U  = instanciar_matriz("U", linhas, colunas)
UR = instanciar_matriz("UR", linhas, colunas)
R  = instanciar_matriz("R", linhas, colunas)
DR = instanciar_matriz("DR", linhas, colunas)
D  = instanciar_matriz("D", linhas, colunas)
DL = instanciar_matriz("DL", linhas, colunas)
L  = instanciar_matriz("L", linhas, colunas)
UL = instanciar_matriz("UL", linhas, colunas)

# Gera cláusulas CNF em lógica proposicional para garantir exatamente N estrelas numa linha/coluna utilizando combinações
def gerar_regras_de_contagem_exata(lista_casas, qtd_exata):
    regras = []
    total_casas = len(lista_casas)

    if qtd_exata == 0:
        for casa in lista_casas:
            regras.append(Not(casa))
        return regras

    if qtd_exata == total_casas:
        for casa in lista_casas:
            regras.append(casa)
        return regras

    for grupo in combinations(lista_casas, qtd_exata + 1):
        grupo_neg = []
        for casa in grupo:
            grupo_neg.append(Not(casa))
        regras.append(Or(grupo_neg))

    tam_grupo_falso = total_casas - qtd_exata + 1
    for grupo in combinations(lista_casas, tam_grupo_falso):
        grupo_norm = []
        for casa in grupo:
            grupo_norm.append(casa)
        regras.append(Or(grupo_norm))

    return regras

# Aplica as restrições numéricas de contagem de estrelas para todas as linhas e colunas do tabuleiro
def aplicar_limites_de_linhas_e_colunas(lim_linhas, lim_colunas):
    regras_lim = []

    for i in range(1, linhas + 1):
        casas_lin = []
        for j in range(1, colunas + 1):
            casas_lin.append(E[i][j])

        lim_atual = lim_linhas[i - 1]
        regras = gerar_regras_de_contagem_exata(casas_lin, lim_atual)
        for regra in regras:
            regras_lim.append(regra)

    for j in range(1, colunas + 1):
        casas_col = []
        for i in range(1, linhas + 1):
            casas_col.append(E[i][j])

        lim_atual = lim_colunas[j - 1]
        regras = gerar_regras_de_contagem_exata(casas_col, lim_atual)
        for regra in regras:
            regras_lim.append(regra)

    return regras_lim

# função responsável por aplicar os cenários(presets)
def aplicar_preset(preset_esc):
    regras_pres = []

    for i in range(1, linhas + 1):
        for j in range(1, colunas + 1):

            dirs = []
            for l, c, d in preset_esc:
                if l == i and c == j:
                    dirs.append(d)

            if "U" in dirs: regras_pres.append(U[i][j])
            else: regras_pres.append(Not(U[i][j]))

            if "D" in dirs: regras_pres.append(D[i][j])
            else: regras_pres.append(Not(D[i][j]))

            if "L" in dirs: regras_pres.append(L[i][j])
            else: regras_pres.append(Not(L[i][j]))

            if "R" in dirs: regras_pres.append(R[i][j])
            else: regras_pres.append(Not(R[i][j]))

            if "UR" in dirs: regras_pres.append(UR[i][j])
            else: regras_pres.append(Not(UR[i][j]))

            if "DR" in dirs: regras_pres.append(DR[i][j])
            else: regras_pres.append(Not(DR[i][j]))

            if "DL" in dirs: regras_pres.append(DL[i][j])
            else: regras_pres.append(Not(DL[i][j]))

            if "UL" in dirs: regras_pres.append(UL[i][j])
            else: regras_pres.append(Not(UL[i][j]))

    return regras_pres

#Essa função dá append na lista caso o elemento não esteja lá,
#garantindo assim que não sejam adicionadas regras repetidas
def add_sem_repetir(lista, elemento):
    for item in lista:
        if str(item) == str(elemento):
            return
    lista.append(elemento)

#função responsável por adicionar as principais restrições proposicionais
def montar_regras():
    regras = []

    regras.extend(aplicar_preset(preset_atual))
    regras.extend(aplicar_limites_de_linhas_e_colunas(limites_linhas_atual, limites_colunas_atual))

    for i in range(1, linhas + 1):
        for j in range(1, colunas + 1):

            #restrições para evitar que setas apontando para locais fora das bordas válidas
            if i == 1:
                add_sem_repetir(regras, Not(U[i][j]))
                add_sem_repetir(regras, Not(UL[i][j]))
                add_sem_repetir(regras, Not(UR[i][j]))

            if j == 1:
                add_sem_repetir(regras, Not(L[i][j]))
                add_sem_repetir(regras, Not(UL[i][j]))
                add_sem_repetir(regras, Not(DL[i][j]))

            if i == linhas:
                add_sem_repetir(regras, Not(D[i][j]))
                add_sem_repetir(regras, Not(DL[i][j]))
                add_sem_repetir(regras, Not(DR[i][j]))

            if j == colunas:
                add_sem_repetir(regras, Not(R[i][j]))
                add_sem_repetir(regras, Not(DR[i][j]))
                add_sem_repetir(regras, Not(UR[i][j]))

            #Restrições para garantir que sejam necessário as setas apontarem para pelo menos alguma estrela
            if i != 1:
                temp = []
                for k in range(1, linhas + 1):
                    if k < i:
                        temp.append(E[k][j])
                regras.append(Implies(U[i][j], Or(temp)))

            if j != 1:
                temp = []
                for k in range(1, colunas + 1):
                    if k < j:
                        temp.append(E[i][k])
                regras.append(Implies(L[i][j], Or(temp)))

            if i != linhas:
                temp = []
                for k in range(1, linhas + 1):
                    if k > i:
                        temp.append(E[k][j])
                regras.append(Implies(D[i][j], Or(temp)))

            if j != colunas:
                temp = []
                for k in range(1, colunas + 1):
                    if k > j:
                        temp.append(E[i][k])
                regras.append(Implies(R[i][j], Or(temp)))

            if (i != linhas and j != colunas):
                temp = []
                z = j + 1
                for k in range(i + 1, linhas + 1):
                    if z <= colunas:
                        temp.append(E[k][z])
                    z += 1
                regras.append(Implies(DR[i][j], Or(temp)))

            if (i != linhas and j != 1):
                temp = []
                z = j - 1
                for k in range(i + 1, linhas + 1):
                    if z >= 1:
                        temp.append(E[k][z])
                    z -= 1
                regras.append(Implies(DL[i][j], Or(temp)))

            if (i != 1 and j != 1):
                temp = []
                z = j - 1
                for k in range(i - 1, 0, -1):
                    if z >= 1:
                        temp.append(E[k][z])
                    z -= 1
                regras.append(Implies(UL[i][j], Or(temp)))

            if (i != 1 and j != colunas):
                temp = []
                z = j + 1
                for k in range(i - 1, 0, -1):
                    if z <= colunas:
                        temp.append(E[k][z])
                    z += 1
                regras.append(Implies(UR[i][j], Or(temp)))

            #seção para evitar sobreposição de elementos
            regras.append(Implies(U[i][j], Not(Or(E[i][j], UR[i][j], R[i][j], DR[i][j], D[i][j], DL[i][j], L[i][j], UL[i][j]))))
            regras.append(Implies(UR[i][j], Not(Or(E[i][j], R[i][j], DR[i][j], D[i][j], DL[i][j], L[i][j], UL[i][j], U[i][j]))))
            regras.append(Implies(R[i][j], Not(Or(E[i][j], UR[i][j], DR[i][j], D[i][j], DL[i][j], L[i][j], UL[i][j], U[i][j]))))
            regras.append(Implies(DR[i][j], Not(Or(E[i][j], UR[i][j], R[i][j], D[i][j], DL[i][j], L[i][j], UL[i][j], U[i][j]))))
            regras.append(Implies(D[i][j], Not(Or(E[i][j], UR[i][j], R[i][j], DR[i][j], DL[i][j], L[i][j], UL[i][j], U[i][j]))))
            regras.append(Implies(DL[i][j], Not(Or(E[i][j], UR[i][j], R[i][j], DR[i][j], D[i][j], L[i][j], UL[i][j], U[i][j]))))
            regras.append(Implies(L[i][j], Not(Or(E[i][j], UR[i][j], R[i][j], DR[i][j], D[i][j], DL[i][j], UL[i][j], U[i][j]))))
            regras.append(Implies(UL[i][j], Not(Or(E[i][j], UR[i][j], R[i][j], DR[i][j], D[i][j], DL[i][j], L[i][j], U[i][j]))))
            regras.append(Implies(E[i][j], Not(Or(UR[i][j], R[i][j], DR[i][j], D[i][j], DL[i][j], L[i][j], UL[i][j], U[i][j]))))

    return regras

# Função para exibir o cenário recém gerado
def exibir_tabuleiro_gerado():
    print("\n--- Tabuleiro Gerado ---")
    
    cabecalho = "   "
    for lim in limites_colunas_atual:
        cabecalho += f" {lim} "
    print(cabecalho)

    dic_pres = {(l, c): d for l, c, d in preset_atual}

    for i in range(1, linhas + 1):
        linha_str = f"{limites_linhas_atual[i-1]} |"
        for j in range(1, colunas + 1):
            chave = (i, j)
            if chave in dic_pres:
                peca = dic_pres[chave]
                if peca == "U": simb = "↑"
                elif peca == "D": simb = "↓"
                elif peca == "L": simb = "←"
                elif peca == "R": simb = "→"
                elif peca == "UR": simb = "↗"
                elif peca == "DR": simb = "↘"
                elif peca == "DL": simb = "↙"
                elif peca == "UL": simb = "↖"
                else: simb = peca
            else:
                simb = "·"
            linha_str += f" {simb} "
        print(linha_str)
    print("-" * (4 + colunas * 3))

if __name__ == "__main__":
    exibir_tabuleiro_gerado()
    
    solver = Solver()
    regras_finais = montar_regras()
    for regra in regras_finais:
        solver.add(regra)
        
    nome_arquivo = f"Setas_e_estrelas_{N}.cnf"
    with open(nome_arquivo, "w") as arq_cnf:
        arq_cnf.write(solver.dimacs())
        
    print(f"\n O arquivo '{nome_arquivo}' foi gerado com sucesso na mesma pasta do seu script.")
