# 1. Importações (sempre no topo)
from datetime import datetime

# 2. Definição das Classes
class Cliente:
    def __init__(self, endereco):
        self.endereco = endereco
        self.contas = []

    def realizar_transacao(self, conta, transacao):
        transacao.registrar(conta)

    def adicionar_conta(self, conta):
        self.contas.append(conta)


class PessoaFisica(Cliente):
    def __init__(self, nome, data_nascimento, cpf, endereco):
        super().__init__(endereco)
        self.nome = nome
        self.data_nascimento = data_nascimento
        self.cpf = cpf


class Historico:
    def __init__(self):
        self._transacoes = []

    @property
    def transacoes(self):
        return self._transacoes

    def adicionar_transacao(self, transacao):
        self._transacoes.append(transacao)

    def contar_saques_hoje(self):
        hoje = datetime.now().date()
        saques_hoje = 0
        for transacao in self._transacoes:
            if transacao["tipo"] == "Saque" and transacao["data_hora"].date() == hoje:
                saques_hoje += 1
        return saques_hoje


class Conta:
    def __init__(self, numero, cliente):
        self._saldo = 0
        self._numero = numero
        self._agencia = "0001"
        self._cliente = cliente
        self._historico = Historico()
        self._limite = 500
        self._limite_saques = 3
        
        self._transacoes_hoje = 0
        self._data_ultima_transacao = None

    @classmethod
    def nova_conta(cls, cliente, numero):
        return cls(numero, cliente)

    @property
    def saldo(self):
        return self._saldo

    @property
    def numero(self):
        return self._numero

    @property
    def agencia(self):
        return self._agencia

    @property
    def cliente(self):
        return self._cliente

    @property
    def historico(self):
        return self._historico
    
    def _resetar_transacoes_diarias(self):
        hoje = datetime.now().date()
        if self._data_ultima_transacao is None or self._data_ultima_transacao.date() != hoje:
            self._transacoes_hoje = 0
            self._data_ultima_transacao = datetime.now()

    def sacar(self, valor):
        self._resetar_transacoes_diarias()

        saldo = self.saldo
        excedeu_saldo = valor > saldo
        excedeu_limite = valor > self._limite
        excedeu_saques = self._historico.contar_saques_hoje() >= self._limite_saques
        excedeu_transacoes_diarias = self._transacoes_hoje >= 10

        if excedeu_saldo:
            print("\n@@@ Operação falhou! Você não tem saldo suficiente. @@@")
        elif excedeu_limite:
            print("\n@@@ Operação falhou! O valor do saque excede o limite. @@@")
        elif excedeu_saques:
            print("\n@@@ Operação falhou! Número máximo de saques excedido. @@@")
        elif excedeu_transacoes_diarias:
            print("\n@@@ Operação falhou! Você excedeu o limite de 10 transações diárias. @@@")
        elif valor > 0:
            self._saldo -= valor
            self._historico.adicionar_transacao(
                {"tipo": "Saque", "valor": valor, "data_hora": datetime.now()}
            )
            self._transacoes_hoje += 1
            print("\n=== Saque realizado com sucesso! ===")
            return True
        else:
            print("\n@@@ Operação falhou! O valor informado é inválido. @@@")
        return False

    def depositar(self, valor):
        self._resetar_transacoes_diarias()
        excedeu_transacoes_diarias = self._transacoes_hoje >= 10

        if excedeu_transacoes_diarias:
            print("\n@@@ Operação falhou! Você excedeu o limite de 10 transações diárias. @@@")
        elif valor > 0:
            self._saldo += valor
            self._historico.adicionar_transacao(
                {"tipo": "Depósito", "valor": valor, "data_hora": datetime.now()}
            )
            self._transacoes_hoje += 1
            print("\n=== Depósito realizado com sucesso! ===")
            return True
        else:
            print("\n@@@ Operação falhou! O valor informado é inválido. @@@")
            return False

# 3. Funções Auxiliares
def exibir_menu():
    menu = """
    [d] Depositar
    [s] Sacar
    [e] Extrato
    [nc] Nova Conta
    [lc] Listar Contas
    [nu] Novo Usuário
    [q] Sair
    => """
    return input(menu)

def filtrar_cliente(cpf, usuarios):
    clientes_filtrados = [cliente for cliente in usuarios if cliente.cpf == cpf]
    return clientes_filtrados[0] if clientes_filtrados else None

def criar_usuario(usuarios):
    cpf = input("Informe o CPF (somente números): ")
    cliente = filtrar_cliente(cpf, usuarios)

    if cliente:
        print("\n@@@ Já existe usuário com esse CPF! @@@")
        return

    nome = input("Informe o nome completo: ")
    data_nascimento = input("Informe a data de nascimento (dd-mm-aaaa): ")
    endereco = input("Informe o endereço (logradouro, nro - bairro - cidade/sigla estado): ")

    cliente = PessoaFisica(nome=nome, data_nascimento=data_nascimento, cpf=cpf, endereco=endereco)
    usuarios.append(cliente)

    print("\n=== Usuário criado com sucesso! ===")

def criar_conta(numero_conta, usuarios, contas):
    cpf = input("Informe o CPF do usuário: ")
    cliente = filtrar_cliente(cpf, usuarios)

    if not cliente:
        print("\n@@@ Usuário não encontrado, fluxo de criação de conta encerrado! @@@")
        return

    conta = Conta.nova_conta(cliente=cliente, numero=numero_conta)
    contas.append(conta)
    cliente.adicionar_conta(conta)
    print("\n=== Conta criada com sucesso! ===")
    return conta

def listar_contas(contas):
    if not contas:
        print("\n@@@ Nenhuma conta cadastrada. @@@")
        return

    for conta in contas:
        print("=" * 100)
        print(f"""
            Agência:\t{conta.agencia}
            C/C:\t\t{conta.numero}
            Titular:\t{conta.cliente.nome}
        """)

def recuperar_conta_cliente(cliente):
    if not cliente.contas:
        print("\n@@@ Cliente não possui conta! @@@")
        return None
    return cliente.contas[0]

# 4. Função Principal (main)
def main():
    usuarios = []
    contas = []
    numero_conta = 0
    
    while True:
        opcao = exibir_menu()

        if opcao == "d":
            cpf = input("Informe o CPF do cliente: ")
            cliente = filtrar_cliente(cpf, usuarios)
            if not cliente:
                print("\n@@@ Cliente não encontrado! @@@")
                continue
            conta = recuperar_conta_cliente(cliente)
            if not conta:
                continue
            valor = float(input("Informe o valor do depósito: "))
            conta.depositar(valor)

        elif opcao == "s":
            cpf = input("Informe o CPF do cliente: ")
            cliente = filtrar_cliente(cpf, usuarios)
            if not cliente:
                print("\n@@@ Cliente não encontrado! @@@")
                continue
            conta = recuperar_conta_cliente(cliente)
            if not conta:
                continue
            valor = float(input("Informe o valor do saque: "))
            conta.sacar(valor)

        elif opcao == "e":
            cpf = input("Informe o CPF do cliente: ")
            cliente = filtrar_cliente(cpf, usuarios)
            if not cliente:
                print("\n@@@ Cliente não encontrado! @@@")
                continue
            conta = recuperar_conta_cliente(cliente)
            if not conta:
                continue
            print("\n============== EXTRATO ==============")
            if not conta.historico.transacoes:
                print("Não foram realizadas movimentações.")
            else:
                for transacao in conta.historico.transacoes:
                    data_formatada = transacao["data_hora"].strftime("%d/%m/%Y %H:%M:%S")
                    print(f"{transacao['tipo']}: R$ {transacao['valor']:.2f} ({data_formatada})")
            print(f"\nSaldo: R$ {conta.saldo:.2f}")
            print("======================================")

        elif opcao == "nu":
            criar_usuario(usuarios)

        elif opcao == "nc":
            numero_conta += 1
            nova_conta_criada = criar_conta(numero_conta, usuarios, contas)
            if not nova_conta_criada:
                numero_conta -= 1

        elif opcao == "lc":
            listar_contas(contas)

        elif opcao == "q":
            break
        else:
            print("\n@@@ Operação inválida, por favor selecione novamente a operação desejada. @@@")

# 5. Ponto de entrada do programa
if __name__ == "__main__":
    main()