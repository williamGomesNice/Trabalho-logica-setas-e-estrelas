# -*- coding: utf-8 -*-
from z3 import *
from itertools import combinations

linhas = 5
colunas = 5

# Converte a matriz de strings dos presets em uma lista de tuplas (linha, coluna, direcao) no formato base-1

def converter_matriz_para_tuplas(matriz_str):
    lista_tuplas = []
    for i in range(len(matriz_str)):
        linha = matriz_str[i]
        elems = linha.split()
        for j in range(len(elems)):
            item = elems[j]
            if item != ".":
                lista_tuplas.append((i + 1, j + 1, item))
    return lista_tuplas

# Cenários predefinidos com setas já definidas e limites de estrelas por linha/coluna

PRESETS = {
    "1": {
        "nome": "Tabuleiro padrão",
        "limites_linhas": [2, 2, 3, 0, 1],
        "limites_colunas": [1, 2, 3, 2, 0],
        "matriz": [
            "DR .  DL .  .",
            ".  R  .  .  UL",
            ".  .  .  .  .",
            ".  U  .  .  .",
            "UR .  .  UL L"
        ]
    },
    "2": {
        "nome": "Seta no meio",
        "limites_linhas": [1, 1, 1, 1, 1],
        "limites_colunas": [1, 1, 1, 1, 1],
        "matriz": [
            ". . . . .",
            ". . . . .",
            ". . U . .",
            ". . . . .",
            ". . . . ."
        ]
    },
    "3": {
        "nome": "Três setas espalhadas",
        "limites_linhas": [2, 1, 0, 1, 2],
        "limites_colunas": [2, 0, 2, 1, 1],
        "matriz": [
            "DR . . . .",
            ".  . . . .",
            "R  . . . .",
            ".  . . . .",
            ".  . . . UL"
        ]
    },
    "4": {
        "nome": "Seta apontando para fora (Insatisfatível)",
        "limites_linhas": [1, 2, 1, 2, 1],
        "limites_colunas": [1, 2, 1, 2, 1],
        "matriz": [
            ". . U . .",
            ". . . . .",
            ". . . . .",
            ". . . . .",
            ". . . . ."
        ]
    },
    "5": {
        "nome": "Quatro setas apontando para o meio (Insatisfatível)",
        "limites_linhas": [2, 2, 0, 2, 2],
        "limites_colunas": [2, 2, 0, 2, 2],
        "matriz": [
            ". . D . .",
            ". . . . .",
            "R . . . L",
            ". . . . .",
            ". . U . ."
        ]
    },
    "6": {
        "nome": "Quinas cruzadas (Insatisfatível)",
        "limites_linhas": [1, 0, 2, 0, 1],
        "limites_colunas": [1, 0, 2, 0, 1],
        "matriz": [
            "DR . . . DL",
            ".  . . . .",
            ".  . . . .",
            ".  . . . .",
            "UR . . . UL"
        ]
    },
    "7": {
        "nome": "Diagonal bloqueada (Insatisfatível)",
        "limites_linhas": [1, 1, 2, 1, 0],
        "limites_colunas": [0, 1, 2, 1, 1],
        "matriz": [
            ". . . . .",
            ". . . . .",
            ". . . . .",
            ". . . DR .",
            ". . . . UL"
        ]
    },
    "8": {
        "nome": "Primeira linha cheia (Insatisfatível)",
        "limites_linhas": [5, 0, 0, 0, 0],
        "limites_colunas": [1, 1, 1, 1, 1],
        "matriz": [
            "R D D D D",
            ". . . . .",
            ". . . . .",
            ". . . . .",
            ". . . . ."
        ]
    },
    "9": {
        "nome": "Anel de setas (Insatisfatível)",
        "limites_linhas": [0, 2, 1, 2, 0],
        "limites_colunas": [0, 2, 1, 2, 0],
        "matriz": [
            ". . . . .",
            ". R . D .",
            ". . . . .",
            ". U . L .",
            ". . . . ."
        ]
    },
    "10": {
        "nome": "Centro espelhado",
        "limites_linhas": [1, 1, 1, 1, 1],
        "limites_colunas": [1, 1, 1, 1, 1],
        "matriz": [
            ". .  .  .  .",
            ". DR .  DL .",
            ". .  .  .  .",
            ". UR .  UL .",
            ". .  .  .  ."
        ]
    },
    "11": {
        "nome": "Canto travado (Insatisfatível)",
        "limites_linhas": [1, 0, 0, 0, 0],
        "limites_colunas": [1, 0, 0, 0, 0],
        "matriz": [
            "D L . . .",
            ". . . . .",
            ". . . . .",
            ". . . . .",
            ". . . . ."
        ]
    },
    "12": {
        "nome": "Tabuleiro limpo",
        "limites_linhas": [0, 0, 0, 0, 0],
        "limites_colunas": [0, 0, 0, 0, 0],
        "matriz": [
            ". . . . .",
            ". . . . .",
            ". . . . .",
            ". . . . .",
            ". . . . ."
        ]
    },
    "13": {
        "nome": "Campo minado",
        "limites_linhas": [2, 0, 1, 0, 2],
        "limites_colunas": [2, 0, 1, 0, 2],
        "matriz": [
            ".  .  .  .  .",
            ".  DR .  DL .",
            ".  .  .  .  .",
            ".  UR .  UL .",
            ".  .  .  .  ."
        ]
    },
    "14": {
        "nome": "Linha transversal para a esquerda",
        "limites_linhas": [1, 1, 1, 1, 1],
        "limites_colunas": [1, 1, 1, 1, 1],
        "matriz": [
            ".  L  .  .  .",
            ".  .  L  .  .",
            ".  .  .  L  .",
            ".  .  .  .  L",
            ".  .  .  .  ."
        ]
    },
    "15": {
        "nome": "Cerco às Bordas",
        "limites_linhas": [3, 0, 0, 0, 3],
        "limites_colunas": [0, 2, 2, 2, 0],
        "matriz": [
            ".  .  .  .  .",
            ".  .  .  .  .",
            ".  D  U  D  .",
            ".  .  .  .  .",
            ".  .  .  .  ."
        ]
    },
    "16": {
        "nome": "Já se foi o disco voador",
        "limites_linhas": [1, 1, 1, 1, 1],
        "limites_colunas": [1, 1, 0, 1, 2],
        "matriz": [
            ".  .  .  .  .",
            ".  .  .  .  U",
            "U  .  .  .  .",
            ".  .  .  U  .",
            ".  U  .  .  ."
        ]
    },
    "17": {
        "nome": "Redemoinho",
        "limites_linhas": [1, 2, 0, 2, 1],
        "limites_colunas": [1, 1, 2, 1, 1],
        "matriz": [
            "DR .  .  .  DL",
            ".  .  D  .  .",
            "UR .  U  .  UL",
            ".  .  .  .  .",
            "UR .  .  .  UL"
        ]
    },
    "18": {
        "nome": "Direções malucas",
        "limites_linhas": [3, 0, 3, 0, 3],
        "limites_colunas": [1, 2, 3, 2, 1],
        "matriz": [
            "DR .  .  .  .",
            "UR .  .  .  UL",
            ".  U  .  D  .",
            "DR .  .  .  DL",
            "UR .  .  .  ."
        ]
    },
    "19": {
        "nome": "Convergência",
        "limites_linhas": [2, 2, 0, 2, 2],
        "limites_colunas": [2, 2, 0, 2, 2],
        "matriz": [
            ".  .  DR .  .",
            ".  .  L  .  .",
            "UR .  UR .  UL",
            ".  .  R  .  .",
            ".  .  UR .  ."
        ]
    },
    "20": {
        "nome": "Caos Ordenado",
        "limites_linhas": [2, 2, 2, 2, 2],
        "limites_colunas": [2, 2, 2, 2, 2],
        "matriz": [
            "DR .  .  DL D",
            ".  L  .  .  .",
            ".  R  .  .  .",
            ".  .  U  D  UL",
            "UR .  .  .  ."
        ]
    }
}

preset_atual = converter_matriz_para_tuplas(PRESETS["1"]["matriz"])
nome_preset_atual = PRESETS["1"]["nome"]
limites_linhas_atual = PRESETS["1"]["limites_linhas"]
limites_colunas_atual = PRESETS["1"]["limites_colunas"]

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

#Exibe o tabuleiro no terminal utilizando símbolos Unicode e também exibe as bordas de restrição

def exibir_tabuleiro(estado_tab, titulo="Tabuleiro"):
    print("\n--- " + titulo + " ---")

    cabecalho = "  "
    for lim in limites_colunas_atual:
        cabecalho = cabecalho + " " + str(lim) + " "
    print(cabecalho)

    for i in range(1, linhas + 1):
        linha_str = str(limites_linhas_atual[i-1]) + " "

        for j in range(1, colunas + 1):
            chave = (i, j)

            if chave in estado_tab:
                peca = estado_tab[chave]

                if peca == "U": simb = "↑"
                elif peca == "D": simb = "↓"
                elif peca == "L": simb = "←"
                elif peca == "R": simb = "→"
                elif peca == "UR": simb = "↗"
                elif peca == "DR": simb = "↘"
                elif peca == "DL": simb = "↙"
                elif peca == "UL": simb = "↖"
                elif peca == "E": simb = "★"
                elif peca == "CONFLITO": simb = "⚠"
                else: simb = peca
            else:
                simb = "·"

            linha_str = linha_str + " " + simb + " "

        print(linha_str)

    print("-------------------------")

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

# Executa o solver Z3 para validar se o problema é SAT/UNSAT e extrai o modelo visual caso haja solução

def verificar_satisfatibilidade():
    print("\nAvaliando as restrições lógicas...")
    solver = Solver()

    regras_finais = montar_regras()
    for regra in regras_finais:
        solver.add(regra)

    resultado = solver.check()
    if resultado == sat:
        print("\nResultado: SAT (Satisfatível) - Existe solução!")
        modelo = solver.model()
        tab_res = {}

        for i in range(1, linhas + 1):
            for j in range(1, colunas + 1):
                if is_true(modelo.evaluate(E[i][j], True)): tab_res[(i, j)] = "E"
                elif is_true(modelo.evaluate(U[i][j], True)): tab_res[(i, j)] = "U"
                elif is_true(modelo.evaluate(D[i][j], True)): tab_res[(i, j)] = "D"
                elif is_true(modelo.evaluate(L[i][j], True)): tab_res[(i, j)] = "L"
                elif is_true(modelo.evaluate(R[i][j], True)): tab_res[(i, j)] = "R"
                elif is_true(modelo.evaluate(UR[i][j], True)): tab_res[(i, j)] = "UR"
                elif is_true(modelo.evaluate(DR[i][j], True)): tab_res[(i, j)] = "DR"
                elif is_true(modelo.evaluate(DL[i][j], True)): tab_res[(i, j)] = "DL"
                elif is_true(modelo.evaluate(UL[i][j], True)): tab_res[(i, j)] = "UL"

        exibir_tabuleiro(tab_res, titulo="Solução")
    else:
        print("\nResultado: UNSAT (Insatisfatível) - Sem solução.")

#Função responsável por criar o arquivo cnf com base no cenário atual

def gerar_arquivo_cnf():
    solver = Solver()

    regras_finais = montar_regras()
    for regra in regras_finais:
        solver.add(regra)
    #essa linha extra garante que o nome do arquivo CNF tenha o nome do cenário
    nome_arquivo = "modelo_" + nome_preset_atual.replace(" ", "_") + ".cnf"
    arq_cnf = open(nome_arquivo, "w")

    arq_cnf.write(solver.dimacs())
    arq_cnf.close()

    print("\nArquivo '" + nome_arquivo + "' gerado com sucesso.")

#menuzinho

def menu():
    global preset_atual, nome_preset_atual, limites_linhas_atual, limites_colunas_atual

    while True:
        print("\n#----------------------------------------#")
        print("Trabalho de Lógica - Setas e Estrelas")
        print("#----------------------------------------#\n")
        print("Cenário: " + nome_preset_atual)

        dic_pres = {}
        for l, c, d in preset_atual:
            dic_pres[(l, c)] = d

        exibir_tabuleiro(dic_pres, titulo="Tabuleiro")

        print("[1] Avaliar satisfabilidade")
        print("[2] Gerar arquivo CNF")
        print("[3] Escolher cenário")
        print("[0] Sair")

        op = input("\nOpção: ")

        if op == "1":
            verificar_satisfatibilidade()
        elif op == "2":
            gerar_arquivo_cnf()
        elif op == "3":
            print("\nCenários:")
            for chave in PRESETS:
                print("[" + chave + "] " + PRESETS[chave]["nome"])

            escolha = input("Número do cenário: ")
            if escolha in PRESETS:
                preset_atual = converter_matriz_para_tuplas(PRESETS[escolha]["matriz"])
                nome_preset_atual = PRESETS[escolha]["nome"]
                limites_linhas_atual = PRESETS[escolha]["limites_linhas"]
                limites_colunas_atual = PRESETS[escolha]["limites_colunas"]
            else:
                print("Inválido.")
        elif op == "0":
            break
        else:
            print("Tente de novo.")

# Garante que o menu principal só seja executado se o arquivo for rodado diretamente, impedindo a execução automática caso o script seja importado como módulo.

if __name__ == "__main__":
    menu()

!pip install z3-solver
