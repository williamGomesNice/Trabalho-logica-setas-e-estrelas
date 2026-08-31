# Trabalho-logica-setas-e-estrelas
Consiste em desenvolver restrições para um problema proposicional, permitindo que assim o problema seja avaliado por softwares que conferem a satisfabilidade.

# Requisitos:
Para o código funcionar é necessário instalar a biblioteca z3-solver através do comando 
pip install z3-solver


# Features:
É possível escolher um dentre vários cenários.

Permite gerar um arquivo cnf com base nesse cenário.

É possível avaliar a satisfabilidade através da biblioteca z3-solver.

# Dados técnicos:
o arquivo cnf é criado na pasta em que o código está rodando.

# Como o código funciona:
O código tem várias funções que injetam proposições lógicas, e a biblioteca z3-solver converte elas para clausulas permitindo gerar o arquivo cnf e avaliar a satisfabilidade.
Devido a versatilidade dessa biblioteca é possível utilizar uma linguagem mais próxima da lógica matemática ao escrever as fórmulas, permitindo utilizar →,∧,∨,¬ dentre outros através das respectivas funções Implies(),And(),Or(),Not(). 
